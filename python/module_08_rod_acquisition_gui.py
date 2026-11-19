"""Display Arduino temperature measurements in a rolling strip chart."""

import csv
import math
import time
import bisect
import json
import hashlib
import sys
from collections import deque
from datetime import datetime
from pathlib import Path

import pyqtgraph as pg
import serial
from PySide6 import QtCore, QtGui, QtWidgets


# ---------- Settings to change before running ----------
SERIAL_PORT = "/dev/cu.usbmodem101"  # Change to your Arduino's serial port
BAUD_RATE = 9600
WINDOW_DURATION_SECONDS = 600.0
UPDATE_INTERVAL_MILLISECONDS = 100
RUN_DATA_DIRECTORY = Path(__file__).resolve().parent / "run_data"
INITIAL_SETPOINT_C = 32.5
MINIMUM_SETPOINT_C = 5.0
MAXIMUM_SETPOINT_C = 56.0  # Module 8 requested-temperature limit; Arduino interlock remains 60 C.
MINIMUM_PERIOD_S = 100.0
SERIAL_STALE_SECONDS = 5.0
INITIAL_PROPORTIONAL_GAIN = 1.0
INITIAL_INTEGRAL_GAIN = 0.08
PWM_LIMIT = 255


# One shared field order ties the serial parser, CSV columns, and sensor plots together.
CSV_COLUMNS = (
    "time_ms", "run_state", "control_mode", "step", "Ta_C", "Tb_C", "period_s",
    "setpoint_C", "feedforward_pwm", "TEC_C", "T1_C", "T2_C", "T3_C", "T4_C", "T5_C",
    "controller_pwm", "heating_to_cooling_ratio", "signed_pwm", "safety",
    "kp", "ki", "ua_pwm", "ub_pwm", "command_seq",
)
TEMPERATURE_COLUMNS = ("tec_C", "rod1_C", "rod2_C", "rod3_C", "rod4_C", "rod5_C")
MODE_CODES = {"Manual": "MANUAL", "Raw PWM sine": "RAW_SINE",
              "Heating-only PWM sine": "RAW_HEAT", "Open-loop feedforward": "FEEDFORWARD",
              "P-only": "P_ONLY", "PI": "PI"}
TRACE_COLORS = ("#d95f02", "#0072B2", "#009E73", "#CC79A7", "#E6AB02", "#6A3D9A")


def parse_measurement(line):
    """Accept only complete Stage 1 records. Preserve every field verbatim.

    Return plotting aliases separately from the raw wire fields. nan means a
    command field does not apply; temperatures must always be finite.
    """
    fields = line.strip().split(",")
    if len(fields) != len(CSV_COLUMNS) + 1 or fields[0] != "DATA":
        return None
    raw = dict(zip(CSV_COLUMNS, fields[1:]))
    try:
        if raw["run_state"] not in ("STOPPED", "RUNNING", "SAFETY", "TIMEOUT"):
            return None
        if raw["control_mode"] not in MODE_CODES.values() or raw["safety"] not in ("OK", "SHUTDOWN", "TIMEOUT"):
            return None
        for key in ("time_ms", "step", "command_seq"):
            if int(raw[key]) < 0:
                return None
        for key in ("TEC_C", "T1_C", "T2_C", "T3_C", "T4_C", "T5_C"):
            if math.isinf(float(raw[key])):
                return None
        if math.isnan(float(raw["TEC_C"])) and raw["safety"] != "SHUTDOWN":
            return None
        signed = int(raw["signed_pwm"])
        if abs(signed) > PWM_LIMIT:
            return None
        for key in ("Ta_C", "Tb_C", "period_s", "setpoint_C", "feedforward_pwm",
                    "controller_pwm", "heating_to_cooling_ratio", "kp", "ki", "ua_pwm", "ub_pwm"):
            if math.isinf(float(raw[key])):
                return None
        if raw["run_state"] != "RUNNING" and signed != 0:
            return None
    except (ValueError, OverflowError):
        return None
    record = dict(raw)
    record["_raw"] = raw
    record["time_s"] = str(int(raw["time_ms"]) / 1000.0)
    for local, wire in zip(TEMPERATURE_COLUMNS, ("TEC_C", "T1_C", "T2_C", "T3_C", "T4_C", "T5_C")):
        record[local] = raw[wire]
    record["pwm"] = str(abs(signed))
    record["heat_cool"] = "1" if signed >= 0 else "0"
    return record


def diagnostic_pwm(mode, elapsed_s, period_s, ua, ub):
    """Raw diagnostic commands deliberately bypass heating/cooling compensation."""
    if period_s < MINIMUM_PERIOD_S or not all(math.isfinite(v) for v in (elapsed_s, period_s, ua, ub)):
        raise ValueError("Finite settings and a period of at least 100 s are required.")
    if mode == "Raw PWM sine" and not 0 < ub <= PWM_LIMIT:
        raise ValueError("Raw sine needs 0 < ub <= 255 PWM.")
    if mode == "Heating-only PWM sine" and not (ua > ub > 0 and ua + ub <= PWM_LIMIT):
        raise ValueError("Heating-only sine needs ua > ub > 0 and ua + ub <= 255.")
    offset = ua if mode == "Heating-only PWM sine" else 0.0
    return offset + ub * math.sin(2 * math.pi * elapsed_s / period_s)


def calculate_p_control(setpoint, temperature, gain):
    """Return temperature error, signed output, PWM magnitude, and direction."""
    error = setpoint - temperature
    signed_pwm = gain * error
    direction = "HEAT" if signed_pwm >= 0 else "COOL"
    pwm = max(0, min(255, int(round(abs(signed_pwm)))))
    return error, signed_pwm, pwm, direction


def compensate_cooling(raw_command, ratio):
    """Scale a negative controller command before applying ±255 saturation."""
    return raw_command if raw_command >= 0 else ratio * raw_command


def sine_setpoint(time_s, origin_s, mean_c, amplitude_c, period_s):
    """Arduino time provides the common phase clock for setpoint and sensors."""
    return mean_c + amplitude_c * math.sin(2 * math.pi * (time_s - origin_s) / period_s)


def slope_feedforward(setpoint, ambient, heat, cool):
    """S18.5: invert measured static slopes; negative PWM uses cooling gain."""
    if not all(math.isfinite(v) for v in (setpoint, ambient, heat, cool)) or min(heat, cool) <= 0:
        raise ValueError("Room temperature must be finite and susceptibilities positive.")
    raw = (setpoint - ambient) / heat
    return compensate_cooling(raw, heat / cool)


def read_feedforward_curve(path):
    """Load measured equilibrium temperature vs signed applied PWM.

    CSV columns: temperature_C,signed_pwm. Positive PWM heats, negative cools.
    The inverse must be strictly monotonic; no extrapolation is allowed.
    """
    with open(path, newline="") as stream:
        rows = list(csv.DictReader(stream))
    points = sorted((float(r["temperature_C"]), float(r["signed_pwm"])) for r in rows)
    if len(points) < 2 or any(not math.isfinite(v) for p in points for v in p):
        raise ValueError("Need at least two finite curve points.")
    if any(abs(pwm) > PWM_LIMIT for _, pwm in points):
        raise ValueError("Curve PWM must be within ±255.")
    if any(b[0] <= a[0] or b[1] <= a[1] for a, b in zip(points, points[1:])):
        raise ValueError("Temperature and signed PWM must both increase strictly.")
    return points


def invert_curve(points, temperature):
    if not points[0][0] <= temperature <= points[-1][0]:
        raise ValueError("Requested temperature is outside the measured curve range.")
    i = max(1, min(len(points)-1, bisect.bisect_left([p[0] for p in points], temperature)))
    t0, u0 = points[i-1]
    t1, u1 = points[i]
    return u0 + (u1-u0) * (temperature-t0) / (t1-t0)


class TemperatureWindow(QtWidgets.QMainWindow):
    """Read Arduino measurements and provide manual serial controls."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Module 8: Angstrom rod acquisition")

        # Keep the rolling chart data separate from the CSV output values.
        self.times = deque()
        self.temperatures = deque()
        # All six deques use the exact CSV names; tec_C aliases the original PI data.
        self.sensor_temperatures = {key: deque() for key in TEMPERATURE_COLUMNS}
        self.sensor_temperatures["tec_C"] = self.temperatures
        self.accepted_lines = 0
        self.rejected_lines = 0
        self.setpoints = deque()
        self.errors = deque()
        self.signed_pwms = deque()
        self.proportional_pwms = deque()
        self.integral_pwms = deque()
        self.requested_pwms = deque()
        self.serial_buffer = b""
        self.latest_temperature = None
        self.last_measurement_time = None
        self.setpoint = INITIAL_SETPOINT_C
        self.proportional_gain = INITIAL_PROPORTIONAL_GAIN
        self.integral_gain = INITIAL_INTEGRAL_GAIN
        self.integral_error = 0.0
        self.proportional_output = 0.0
        self.integral_output = 0.0
        self.requested_output = 0.0
        self.applied_output = 0.0
        self.raw_controller_output = 0.0
        self.wave_running = False
        self.wave_origin_s = None
        self.wave_mean_c = 40.0
        self.wave_amplitude_c = 10.0
        self.wave_period_s = 100.0
        self.feedforward_points = None
        self.feedforward_source = "Measured slopes: S18.5 piecewise linear map"
        self.last_valid_host_time = None
        self.output_stopped = True
        self.segment_id = 0
        self.command_sequence = 0
        self.serial_failed = False
        self.diagnostic_ua = 40.0
        self.diagnostic_ub = 10.0
        self.last_wire_time_ms = None
        self.event_file = None

        # Create the manual controls and the live values shown above the plots.
        controls = QtWidgets.QGroupBox("Manual controls")
        controls_layout = QtWidgets.QGridLayout(controls)

        self.direction_switch = QtWidgets.QCheckBox("HEAT")
        self.direction_switch.setChecked(True)
        self.direction_switch.toggled.connect(self.direction_changed)
        controls_layout.addWidget(QtWidgets.QLabel("Direction"), 0, 0)
        controls_layout.addWidget(self.direction_switch, 0, 1)

        self.pwm_slider = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
        self.pwm_slider.setRange(0, 255)
        self.pwm_slider.setValue(0)
        self.pwm_slider.valueChanged.connect(self.slider_changed)
        controls_layout.addWidget(QtWidgets.QLabel("PWM"), 1, 0)
        controls_layout.addWidget(self.pwm_slider, 1, 1)

        self.pwm_input = QtWidgets.QLineEdit("0")
        self.pwm_input.setValidator(QtGui.QIntValidator(0, 255, self))
        self.pwm_input.setMaximumWidth(80)
        self.pwm_input.editingFinished.connect(self.text_pwm_changed)
        controls_layout.addWidget(self.pwm_input, 1, 2)

        self.control_mode = QtWidgets.QComboBox()
        self.control_mode.addItems(list(MODE_CODES))
        self.control_mode.currentTextChanged.connect(self.control_mode_changed)
        controls_layout.addWidget(QtWidgets.QLabel("Controller"), 2, 0)
        controls_layout.addWidget(self.control_mode, 2, 1)

        self.setpoint_input = QtWidgets.QLineEdit(str(INITIAL_SETPOINT_C))
        self.setpoint_input.setValidator(
            QtGui.QDoubleValidator(MINIMUM_SETPOINT_C, MAXIMUM_SETPOINT_C, 2, self)
        )
        self.setpoint_input.setMaximumWidth(80)
        self.setpoint_input.editingFinished.connect(self.setpoint_changed)
        controls_layout.addWidget(QtWidgets.QLabel("Constant setpoint (5–56 C)"), 2, 2)
        controls_layout.addWidget(self.setpoint_input, 2, 3)

        self.gain_input = QtWidgets.QLineEdit(str(INITIAL_PROPORTIONAL_GAIN))
        self.gain_input.setValidator(QtGui.QDoubleValidator(0.0, 1000.0, 2, self))
        self.gain_input.setMaximumWidth(80)
        self.gain_input.editingFinished.connect(self.gain_changed)
        controls_layout.addWidget(QtWidgets.QLabel("Kp (PWM/C)"), 3, 0)
        controls_layout.addWidget(self.gain_input, 3, 1)

        self.integral_gain_input = QtWidgets.QLineEdit(str(INITIAL_INTEGRAL_GAIN))
        self.integral_gain_input.setValidator(
            QtGui.QDoubleValidator(0.0, 1000.0, 4, self)
        )
        self.integral_gain_input.setMaximumWidth(80)
        self.integral_gain_input.editingFinished.connect(self.integral_gain_changed)
        self.integral_gain_input.setEnabled(False)
        controls_layout.addWidget(QtWidgets.QLabel("Ki (PWM/(C s))"), 3, 2)
        controls_layout.addWidget(self.integral_gain_input, 3, 3)

        self.zero_integral_button = QtWidgets.QPushButton("Zero integral")
        self.zero_integral_button.clicked.connect(self.zero_integral)
        controls_layout.addWidget(self.zero_integral_button, 4, 0, 1, 2)

        self.new_run_button = QtWidgets.QPushButton("New run CSV")
        self.new_run_button.clicked.connect(self.start_new_run)
        controls_layout.addWidget(self.new_run_button, 4, 2, 1, 2)
        self.csv_filename_value = QtWidgets.QLabel("No run file")
        controls_layout.addWidget(QtWidgets.QLabel("Current CSV"), 5, 0)
        controls_layout.addWidget(self.csv_filename_value, 5, 1, 1, 3)
        self.csv_filename_value.setWordWrap(True)
        self.csv_filename_value.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Ignored,
            QtWidgets.QSizePolicy.Policy.Preferred,
        )

        self.temperature_value = QtWidgets.QLabel("-- C")
        self.pwm_value = QtWidgets.QLabel("--")
        self.direction_value = QtWidgets.QLabel("--")
        self.time_value = QtWidgets.QLabel("-- s")
        self.error_value = QtWidgets.QLabel("-- C")
        self.proportional_pwm_value = QtWidgets.QLabel("--")
        self.integral_pwm_value = QtWidgets.QLabel("--")
        self.requested_pwm_value = QtWidgets.QLabel("--")
        self.applied_pwm_value = QtWidgets.QLabel("--")
        live_values = QtWidgets.QFormLayout()
        live_values.addRow("TEC (A0)", self.temperature_value)
        self.sensor_values = {"tec_C": self.temperature_value}
        for channel, key in enumerate(TEMPERATURE_COLUMNS[1:], start=1):
            value = QtWidgets.QLabel("-- C")
            self.sensor_values[key] = value
            live_values.addRow(f"Rod {channel} (A{channel})", value)
        self.safety_value = QtWidgets.QLabel("Waiting for DATA")
        self.line_count_value = QtWidgets.QLabel("Accepted: 0 | Rejected: 0")
        live_values.addRow("Arduino safety", self.safety_value)
        live_values.addRow("Serial lines", self.line_count_value)
        live_values.addRow("PWM", self.pwm_value)
        live_values.addRow("Direction", self.direction_value)
        live_values.addRow("Elapsed time", self.time_value)
        self.current_setpoint_value = QtWidgets.QLabel(f"{self.setpoint:.2f} C")
        live_values.addRow("Current requested setpoint", self.current_setpoint_value)
        live_values.addRow("Error", self.error_value)
        live_values.addRow("uP", self.proportional_pwm_value)
        live_values.addRow("uI", self.integral_pwm_value)
        self.raw_controller_value = QtWidgets.QLabel("0.00")
        self.ratio_value = QtWidgets.QLabel("2.4902")
        live_values.addRow("Raw P/PI command", self.raw_controller_value)
        live_values.addRow("Cooling multiplier r", self.ratio_value)
        live_values.addRow("Compensated request", self.requested_pwm_value)
        live_values.addRow("Applied u", self.applied_pwm_value)
        controls_layout.addLayout(live_values, 7, 0, 1, 4)

        # Waveform settings are applied only when Start / apply is pressed.
        wave_box = QtWidgets.QGroupBox("Sinusoidal drive: Ta + Tb sin(2πt / period)")
        wave_layout = QtWidgets.QFormLayout(wave_box)
        self.mean_input = QtWidgets.QLineEdit("40")
        self.amplitude_input = QtWidgets.QLineEdit("10")
        self.period_input = QtWidgets.QLineEdit("100")
        self.ambient_input = QtWidgets.QLineEdit("22")
        self.ua_input = QtWidgets.QLineEdit("40")
        self.ub_input = QtWidgets.QLineEdit("10")
        self.heating_chi_input = QtWidgets.QLineEdit("0.4872434257285")
        self.cooling_chi_input = QtWidgets.QLineEdit("0.19566755027076152")
        for label, widget in (
            ("Mean Ta (°C)", self.mean_input), ("Amplitude Tb (°C)", self.amplitude_input),
            ("Period (s; minimum 100)", self.period_input),
            ("Diagnostic mean ua (PWM; heating-only)", self.ua_input),
            ("Diagnostic amplitude ub (PWM)", self.ub_input),
            ("Measured room temperature (°C)", self.ambient_input),
            ("Measured heating χ (°C/PWM)", self.heating_chi_input),
            ("Measured cooling χ (°C/PWM)", self.cooling_chi_input),
        ):
            wave_layout.addRow(label, widget)
        self.load_curve_button = QtWidgets.QPushButton("Load optional curve CSV (archival; slope map remains active)")
        self.load_curve_button.clicked.connect(self.load_feedforward_curve)
        wave_layout.addRow(self.load_curve_button)
        for widget in (self.heating_chi_input, self.cooling_chi_input):
            widget.editingFinished.connect(self.compensation_changed)
        self.curve_label = QtWidgets.QLabel("Feedforward uses measured χh and χc; curve file not required (S18.5).")
        self.curve_label.setWordWrap(True)
        wave_layout.addRow(self.curve_label)
        self.wave_status = QtWidgets.QLabel("Prepared reduced pilot: 30–50 °C, 100 s. Historical curve requires apparatus verification; output stopped.")
        self.wave_status.setWordWrap(True)
        wave_layout.addRow(self.wave_status)
        self.start_wave_button = QtWidgets.QPushButton("Start / apply sine settings")
        self.start_wave_button.clicked.connect(self.start_waveform)
        wave_layout.addRow(self.start_wave_button)
        self.stop_button = QtWidgets.QPushButton("STOP OUTPUT (keep recording)")
        self.stop_button.clicked.connect(self.stop_output)
        wave_layout.addRow(self.stop_button)
        controls_layout.addWidget(wave_box, 6, 0, 1, 4)

        # The first plot displays the measured temperature over Arduino time.
        self.temperature_plot = pg.PlotWidget()
        self.temperature_plot.setLabel("bottom", "Time", units="s")
        self.temperature_plot.setLabel("left", "Temperature", units="C")
        self.temperature_plot.enableAutoRange()
        self.temperature_plot.showGrid(x=True, y=True, alpha=0.25)
        self.temperature_plot.addLegend()
        self.temperature_curve = self.temperature_plot.plot(
            pen=pg.mkPen(TRACE_COLORS[0], width=3), name="TEC (A0)"
        )
        # Fixed colors and labels identify the same sensors throughout the run.
        self.sensor_curves = {"tec_C": self.temperature_curve}
        for channel, key in enumerate(TEMPERATURE_COLUMNS[1:], start=1):
            self.sensor_curves[key] = self.temperature_plot.plot(
                pen=pg.mkPen(TRACE_COLORS[channel], width=1.5),
                name=f"Rod {channel} (A{channel})",
            )
        self.setpoint_curve = self.temperature_plot.plot(
            pen=pg.mkPen("#008c95", width=2, style=QtCore.Qt.PenStyle.DashLine),
            name="Setpoint",
        )
        # Plot error separately because it is a temperature difference rather than
        # an absolute temperature.
        self.error_plot = pg.PlotWidget()
        self.error_plot.setLabel("bottom", "Time", units="s")
        self.error_plot.setLabel("left", "Error (setpoint - measured)", units="C")
        self.error_plot.showGrid(x=True, y=True, alpha=0.25)
        self.error_curve = self.error_plot.plot(pen=pg.mkPen("#555555", width=2))

        # A signed PWM plot displays magnitude and direction at the same time:
        # positive is HEAT, negative is COOL, and zero is off.
        self.pwm_plot = pg.PlotWidget()
        self.pwm_plot.setLabel("bottom", "Time", units="s")
        self.pwm_plot.setLabel("left", "Signed PWM (+ heat / - cool)")
        self.pwm_plot.setYRange(-255, 255)
        self.pwm_plot.showGrid(x=True, y=True, alpha=0.25)
        self.pwm_plot.addLegend()
        self.pwm_curve = self.pwm_plot.plot(
            pen=pg.mkPen("#000000", width=2), name="Applied u"
        )
        self.proportional_pwm_curve = self.pwm_plot.plot(
            pen=pg.mkPen("#1f78b4", width=2), name="uP"
        )
        self.integral_pwm_curve = self.pwm_plot.plot(
            pen=pg.mkPen("#e66101", width=2), name="uI"
        )
        self.requested_pwm_curve = self.pwm_plot.plot(
            pen=pg.mkPen("#7b3294", width=1, style=QtCore.Qt.PenStyle.DashLine),
            name="Compensated request",
        )

        self.raw_controller_curve = self.pwm_plot.plot(
            pen=pg.mkPen("#888888", width=1), name="Raw P/PI command"
        )
        self.raw_controller_pwms = deque()

        # Two resizable columns: scrollable controls left, stacked graphs right.
        central_widget = QtWidgets.QWidget()
        layout = QtWidgets.QHBoxLayout(central_widget)
        splitter = QtWidgets.QSplitter(QtCore.Qt.Orientation.Horizontal)
        controls_scroll = QtWidgets.QScrollArea()
        controls_scroll.setWidgetResizable(True)
        controls_scroll.setMinimumWidth(440)
        controls_scroll.setWidget(controls)
        controls_layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)

        graphs = QtWidgets.QWidget()
        graphs_layout = QtWidgets.QVBoxLayout(graphs)
        graphs_layout.setContentsMargins(0, 0, 0, 0)
        graphs_layout.addWidget(self.temperature_plot, 3)
        graphs_layout.addWidget(self.error_plot, 1)
        graphs_layout.addWidget(self.pwm_plot, 2)
        splitter.addWidget(controls_scroll)
        splitter.addWidget(graphs)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([480, 920])
        layout.addWidget(splitter)
        self.setCentralWidget(central_widget)

        # Start with the TEC off and put the Arduino under serial control.
        self.serial_port = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0, write_timeout=0.25)
        self.send_control_command(0, "HEAT")
        self.csv_file = None
        self.csv_writer = None
        self.open_new_csv()

        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.read_measurements)
        if not self.serial_failed:
            self.timer.start(UPDATE_INTERVAL_MILLISECONDS)

    def open_new_csv(self):
        """Create a uniquely named CSV for the current controller settings."""
        RUN_DATA_DIRECTORY.mkdir(parents=True, exist_ok=True)
        mode = self.control_mode.currentText().lower().replace("-", "_")
        kp = f"{self.proportional_gain:g}".replace(".", "p")
        ki = f"{self.integral_gain:g}".replace(".", "p")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"run_{timestamp}_{mode}_kp{kp}_ki{ki}.csv"
        path = RUN_DATA_DIRECTORY / filename
        self.csv_file = open(path, "x", newline="")
        self.csv_writer = csv.writer(self.csv_file)
        # Exclusive "x" mode above prevents overwriting any earlier run.
        self.csv_writer.writerow(CSV_COLUMNS)
        self.csv_file.flush()
        # The primary CSV is the complete Arduino record. This supplemental log
        # records the NEXT host decision, matched using Arduino time_s.
        command_path = path.with_name(path.stem + "_commands.csv")
        self.command_file = open(command_path, "x", newline="")
        self.command_writer = csv.writer(self.command_file)
        self.command_writer.writerow([
            "time_s", "gui_setpoint_C", "controller_mode", "kp_pwm_per_C",
            "ki_pwm_per_C_s", "requested_signed_pwm", "commanded_signed_pwm",
            "waveform", "Ta_C", "Tb_C", "period_s", "wave_origin_s", "phase_rad",
            "segment_id", "ambient_C", "heating_chi_C_per_pwm", "cooling_chi_C_per_pwm",
            "feedforward_source", "output_stopped", "host_monotonic_s",
            "raw_controller_signed_pwm", "cooling_multiplier_r", "measured_rod_base_C",
        ])
        self.command_file.flush()
        event_path = path.with_name(path.stem + "_events.jsonl")
        self.event_file = open(event_path, "x")
        self.log_event("new_run")
        self.event_file.write(json.dumps(dict(
            event="acquisition_metadata", serial_port=SERIAL_PORT, baud_rate=BAUD_RATE,
            temperature_limit_C=MAXIMUM_SETPOINT_C, serial_stale_seconds=SERIAL_STALE_SECONDS,
            csv_columns=CSV_COLUMNS, waveform_clock="Arduino time_s; phase zero at first sample after Start",
            command_semantics="Host command sent after acquiring the timestamped DATA record; primary signed_pwm reports Arduino output",
            gui_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        )) + "\n")
        self.event_file.flush()
        self.csv_filename_value.setText(f"Raw: {path}\nGUI setpoints: {command_path}")

    def start_new_run(self, checked=False):
        """Safely stop output and begin recording into a fresh run file."""
        self.stop_output()
        if self.csv_file is not None:
            self.csv_file.close()
            self.command_file.close()
            self.event_file.close()
        for values in (
            self.times,
            self.temperatures,
            self.setpoints,
            self.errors,
            self.signed_pwms,
            self.proportional_pwms,
            self.integral_pwms,
            self.requested_pwms,
            self.raw_controller_pwms,
        ):
            values.clear()
        for values in self.sensor_temperatures.values():
            values.clear()
        self.last_measurement_time = None
        self.open_new_csv()

    def set_pwm_value(self, pwm):
        """Keep the slider and text box synchronized at a valid PWM value."""
        pwm = max(0, min(255, pwm))
        self.pwm_slider.blockSignals(True)
        self.pwm_input.blockSignals(True)
        self.pwm_slider.setValue(pwm)
        self.pwm_input.setText(str(pwm))
        self.pwm_slider.blockSignals(False)
        self.pwm_input.blockSignals(False)
        return pwm

    def send_control_command(self, pwm, direction=None):
        """Send one direction and PWM command to the Arduino."""
        if direction is None:
            direction = "HEAT" if self.direction_switch.isChecked() else "COOL"
        if pwm and (self.output_stopped or self.latest_temperature is None
                    or self.last_valid_host_time is None
                    or time.monotonic() - self.last_valid_host_time > SERIAL_STALE_SECONDS):
            pwm = 0
        signed = int(pwm if direction == "HEAT" else -pwm)
        mode = self.control_mode.currentText()
        running = not self.output_stopped
        diagnostic = mode in ("Raw PWM sine", "Heating-only PWM sine")
        nan = float("nan")
        ff = self.requested_output if running and mode == "Open-loop feedforward" else nan
        raw = self.raw_controller_output if running and self.feedback_enabled() else nan
        try:
            ratio = self.cooling_ratio() if mode in ("P-only", "PI") else nan
        except ValueError:
            ratio = nan
        self.command_sequence += 1
        # A single atomic frame carries the PWM and its metadata. Arduino echoes
        # this applied frame in DATA; a later host decision never rewrites a row.
        values = ["FRAME", "RUNNING" if running else "STOPPED", MODE_CODES[mode],
                  self.segment_id, self.wave_mean_c if self.wave_running and not diagnostic else nan,
                  self.wave_amplitude_c if self.wave_running and not diagnostic else nan,
                  self.wave_period_s if self.wave_running else nan,
                  self.setpoint if not diagnostic else nan, ff, raw, ratio, signed,
                  self.proportional_gain, self.integral_gain,
                  self.diagnostic_ua if diagnostic else nan,
                  self.diagnostic_ub if diagnostic else nan, self.command_sequence]
        command = ",".join(f"{v:.6g}" if isinstance(v, float) else str(v) for v in values) + "\n"
        if self.serial_failed:
            self.output_stopped = True
            self.wave_running = False
            return
        try:
            payload = command.encode("ascii")
            if self.serial_port.write(payload) != len(payload):
                raise serial.SerialTimeoutException("Incomplete serial command")
        except (serial.SerialException, OSError) as error:
            self.handle_serial_failure(error)

    def handle_serial_failure(self, error):
        """Never retry a blocked USB write from the GUI thread or auto-restart."""
        if self.serial_failed:
            return
        self.serial_failed = True
        self.output_stopped = True
        self.wave_running = False
        self.wave_origin_s = None
        self.integral_error = 0.0
        self.proportional_output = self.integral_output = 0.0
        self.requested_output = self.applied_output = self.raw_controller_output = 0.0
        self.set_pwm_value(0)
        if hasattr(self, "timer"):
            self.timer.stop()
        self.wave_status.setText(
            f"Serial connection failed: {error}. Turn TEC power off; reconnect USB and restart GUI. "
            "A zero command could not be confirmed; Arduino has a 4 s watchdog."
        )
        self.log_event("serial_failure_output_inhibited")
        if getattr(self, "event_file", None) is not None:
            self.event_file.write(json.dumps(dict(event="serial_error_detail", error=str(error))) + "\n")
            self.event_file.flush()

    def feedback_enabled(self):
        """Return True when either feedback controller is selected."""
        return self.control_mode.currentText() in ("P-only", "PI")

    def control_mode_changed(self, mode):
        """Pass through zero; preserve sine phase when comparing modes."""
        self.send_control_command(0, "HEAT")
        self.set_pwm_value(0)
        self.zero_integral(update_output=False)
        automatic = mode != "Manual"
        self.direction_switch.setEnabled(not automatic)
        self.pwm_slider.setEnabled(not automatic)
        self.pwm_input.setEnabled(not automatic)
        self.integral_gain_input.setEnabled(mode == "PI")
        if mode == "Manual":
            self.stop_output()
        elif self.wave_running:
            if mode == "Open-loop feedforward" and not self.feedforward_ready():
                self.stop_output()
                self.wave_status.setText("Feedforward unavailable: check measured slopes and room temperature.")
        self.segment_id += 1
        self.log_event("controller_mode_changed")

    def setpoint_changed(self):
        """Validate the setpoint and update an active P controller."""
        try:
            setpoint = float(self.setpoint_input.text())
        except ValueError:
            setpoint = INITIAL_SETPOINT_C
        if not math.isfinite(setpoint):
            setpoint = INITIAL_SETPOINT_C
        setpoint = max(MINIMUM_SETPOINT_C, min(MAXIMUM_SETPOINT_C, setpoint))
        self.wave_running = False
        self.wave_origin_s = None
        self.setpoint = setpoint
        self.setpoint_input.setText(f"{setpoint:g}")
        self.log_event("constant_setpoint_changed")
        # Explicit setpoint edit enables the existing constant-temperature mode.
        self.output_stopped = False
        if self.feedback_enabled():
            self.update_feedback_control(0.0)

    def gain_changed(self):
        """Validate the proportional gain and update an active controller."""
        try:
            gain = float(self.gain_input.text())
        except ValueError:
            gain = INITIAL_PROPORTIONAL_GAIN
        gain = max(0.0, min(1000.0, gain)) if math.isfinite(gain) else 0.0
        self.proportional_gain = gain
        self.gain_input.setText(f"{gain:g}")
        self.log_event("kp_changed")
        if self.feedback_enabled():
            self.update_feedback_control(0.0)

    def integral_gain_changed(self):
        """Validate the integral gain without advancing the integral state."""
        try:
            gain = float(self.integral_gain_input.text())
        except ValueError:
            gain = INITIAL_INTEGRAL_GAIN
        gain = max(0.0, min(1000.0, gain)) if math.isfinite(gain) else 0.0
        self.integral_gain = gain
        self.integral_gain_input.setText(f"{gain:g}")
        self.log_event("ki_changed")
        if self.feedback_enabled():
            self.update_feedback_control(0.0)

    def zero_integral(self, checked=False, update_output=True):
        """Clear PI controller memory before a new comparison."""
        self.integral_error = 0.0
        self.integral_output = 0.0
        self.integral_pwm_value.setText("0.00")
        if update_output and self.feedback_enabled():
            self.update_feedback_control(0.0)

    def update_feedback_control(self, delta_time):
        """Calculate P/PI output and apply conditional-integration anti-windup."""
        if self.latest_temperature is None or self.output_stopped:
            self.set_pwm_value(0)
            self.send_control_command(0, "HEAT")
            return

        try:
            ratio = self.cooling_ratio()
        except ValueError as error:
            self.stop_output()
            self.wave_status.setText(str(error))
            return
        error = self.setpoint - self.latest_temperature
        u_p = self.proportional_gain * error

        if self.control_mode.currentText() == "PI" and delta_time > 0.0:
            candidate_integral = self.integral_error + error * delta_time
            candidate_u_i = self.integral_gain * candidate_integral
            # Saturation occurs AFTER cooling scaling, so test that same command.
            candidate_raw = u_p + candidate_u_i
            candidate_request = compensate_cooling(candidate_raw, ratio)
            pushes_high = candidate_request > PWM_LIMIT and error > 0.0
            pushes_low = candidate_request < -PWM_LIMIT and error < 0.0
            if not (pushes_high or pushes_low):
                self.integral_error = candidate_integral

        if self.control_mode.currentText() == "PI":
            u_i = self.integral_gain * self.integral_error
        else:
            self.integral_error = 0.0
            u_i = 0.0

        self.raw_controller_output = u_p + u_i
        requested = compensate_cooling(self.raw_controller_output, ratio)
        self.raw_controller_value.setText(f"{self.raw_controller_output:.2f}")
        self.ratio_value.setText(f"{ratio:.4f}")
        applied = max(-PWM_LIMIT, min(PWM_LIMIT, requested))
        direction = "HEAT" if applied >= 0.0 else "COOL"
        pwm = int(round(abs(applied)))

        self.proportional_output = u_p
        self.integral_output = u_i
        self.requested_output = requested
        self.applied_output = float(pwm if direction == "HEAT" else -pwm)
        self.error_value.setText(f"{error:.2f} C")
        self.proportional_pwm_value.setText(f"{u_p:.2f}")
        self.integral_pwm_value.setText(f"{u_i:.2f}")
        self.requested_pwm_value.setText(f"{requested:.2f}")
        self.applied_pwm_value.setText(f"{self.applied_output:.0f}")
        self.set_pwm_value(pwm)
        self.direction_switch.setText(direction)
        self.direction_switch.blockSignals(True)
        self.direction_switch.setChecked(direction == "HEAT")
        self.direction_switch.blockSignals(False)
        self.send_control_command(pwm, direction)

    def slider_changed(self, pwm):
        """Send a command when the user moves the PWM slider."""
        self.wave_running = False
        self.output_stopped = False
        pwm = self.set_pwm_value(pwm)
        self.send_control_command(pwm)

    def text_pwm_changed(self):
        """Clamp typed PWM input and send the resulting command."""
        try:
            pwm = int(self.pwm_input.text())
        except ValueError:
            pwm = 0
        self.wave_running = False
        self.output_stopped = False
        pwm = self.set_pwm_value(pwm)
        self.send_control_command(pwm)

    def direction_changed(self, heating):
        """Send the current PWM with the newly selected direction."""
        self.direction_switch.setText("HEAT" if heating else "COOL")
        self.send_control_command(self.pwm_slider.value())

    def read_measurements(self):
        """Handle USB disconnects without crashing or freezing the event loop."""
        if self.serial_failed:
            return
        try:
            self._read_measurements()
        except (serial.SerialException, OSError) as error:
            self.handle_serial_failure(error)

    def _read_measurements(self):
        """Read complete records; cap work per tick so controls stay responsive."""
        if (not self.output_stopped and self.last_valid_host_time is not None
                and time.monotonic() - self.last_valid_host_time > SERIAL_STALE_SECONDS):
            self.stop_output()
            self.wave_status.setText("Stopped: no valid DATA for 5 s. Check serial connection.")
        if self.serial_port.in_waiting:
            self.serial_buffer += self.serial_port.read(self.serial_port.in_waiting)

        processed = 0
        while b"\n" in self.serial_buffer and processed < 20:
            if self.serial_failed:
                break
            processed += 1
            raw_line, self.serial_buffer = self.serial_buffer.split(b"\n", 1)
            # Process complete newline-terminated records only. Never drop bad bytes
            # silently: a corrupted number must not become a valid measurement.
            line = ""
            try:
                line = raw_line.decode("ascii")
                measurement = parse_measurement(line)
            except UnicodeDecodeError:
                measurement = None
            if measurement is None:
                if line.startswith("DATA,time_s,"):
                    self.stop_output()
                    self.wave_status.setText("Old Arduino format: upload the updated Module 8 sketch before continuing.")
                self.rejected_lines += 1  # Includes headers and diagnostics ignored.
                self.update_line_counts()
                continue
            self.accepted_lines += 1
            self.update_line_counts()

            # Store every accepted RAW field before processing the next command.
            self.csv_writer.writerow([measurement["_raw"][key] for key in CSV_COLUMNS])
            self.csv_file.flush()  # Flush every sample, including long acquisitions.
            wire_time = int(measurement["time_ms"])
            if self.last_wire_time_ms is not None and wire_time > self.last_wire_time_ms + 5000:
                self.log_event("missing_record_gap_over_5s")
                self.wave_status.setText("Record gap over 5 s: inspect saved data.")
            self.last_wire_time_ms = wire_time
            time_seconds = float(measurement["time_s"])
            temperature = float(measurement["tec_C"])
            pwm = int(measurement["pwm"])
            heat_cool = int(measurement["heat_cool"])
            self.safety_value.setText(measurement["safety"])

            if self.last_measurement_time is not None and time_seconds < self.last_measurement_time:
                self.stop_output()
                self.wave_status.setText("Arduino clock reset: stopped. Restart drive explicitly.")
                for values in (self.times, self.setpoints, self.errors, self.signed_pwms,
                               self.proportional_pwms, self.integral_pwms, self.requested_pwms, self.raw_controller_pwms):
                    values.clear()
                for values in self.sensor_temperatures.values():
                    values.clear()
            self.last_valid_host_time = time.monotonic()
            if self.last_measurement_time is None or time_seconds <= self.last_measurement_time:
                delta_time = 0.0
            else:
                delta_time = time_seconds - self.last_measurement_time
            self.last_measurement_time = time_seconds
            # Rod temperatures never enter PI. Inhibit output on an A0 shutdown.
            self.latest_temperature = temperature if measurement["safety"] == "OK" else None

            if self.wave_running and not self.output_stopped:
                if self.wave_origin_s is None:
                    self.wave_origin_s = time_seconds
                    self.log_event("sine_phase_origin")
                self.setpoint = sine_setpoint(time_seconds, self.wave_origin_s,
                                              self.wave_mean_c, self.wave_amplitude_c, self.wave_period_s)

            rod_base = float(measurement["rod1_C"])
            # T1 is monitored for the Module 8 rod-base limit; A0 still supplies PI.
            if (measurement["safety"] != "OK" or temperature <= 5
                    or not math.isfinite(temperature) or not math.isfinite(rod_base)
                    or temperature >= MAXIMUM_SETPOINT_C or rod_base >= 56.0):
                self.latest_temperature = None
                self.stop_output()
                self.wave_status.setText("Stopped: A0 safety or T1 rod-base 56 C limit. Restart explicitly after recovery.")
                self.send_control_command(0, "HEAT")
                self.set_pwm_value(0)
                self.zero_integral(update_output=False)
                self.proportional_output = 0.0
                self.requested_output = 0.0
                self.applied_output = 0.0
                self.applied_pwm_value.setText("0")
            elif self.output_stopped:
                self.send_control_command(0, "HEAT")
            elif self.control_mode.currentText() in ("Raw PWM sine", "Heating-only PWM sine"):
                self.update_diagnostic_control(time_seconds)
            elif self.control_mode.currentText() == "Open-loop feedforward":
                self.update_feedforward_control()
            elif self.feedback_enabled():
                self.update_feedback_control(delta_time)
            else:
                self.proportional_output = 0.0
                self.integral_output = 0.0
                self.requested_output = float(pwm if heat_cool else -pwm)
                self.applied_output = self.requested_output
                self.proportional_pwm_value.setText("0.00")
                self.integral_pwm_value.setText("0.00")
                self.raw_controller_output = float("nan")  # Manual mode has no P/PI command.
                self.raw_controller_value.setText("—")
                self.requested_pwm_value.setText(f"{self.requested_output:.2f}")
                self.applied_pwm_value.setText(f"{self.applied_output:.0f}")

            # Supplemental NEXT host decision. The primary DATA row above already
            # contains the actual echoed command that belonged to the measurement.
            self.command_writer.writerow([
                time_seconds, self.setpoint, self.control_mode.currentText(),
                self.proportional_gain, self.integral_gain,
                self.requested_output, self.applied_output,
                "sine" if self.wave_running else "constant", self.wave_mean_c,
                self.wave_amplitude_c, self.wave_period_s, self.wave_origin_s,
                ((2 * math.pi * (time_seconds - self.wave_origin_s) / self.wave_period_s)
                 if self.wave_origin_s is not None else ""),
                self.segment_id, self.ambient_input.text(), self.heating_chi_input.text(),
                self.cooling_chi_input.text(), self.feedforward_source,
                self.output_stopped, time.monotonic(),
                self.raw_controller_output, self.ratio_value.text(), rod_base,
            ])
            self.command_file.flush()
            error = self.setpoint - temperature

            setpoint = float(measurement["setpoint_C"])
            self.times.append(time_seconds)
            # Store uncorrected temperatures under the same names used in CSV.
            for key in TEMPERATURE_COLUMNS:
                value = float(measurement[key])
                self.sensor_temperatures[key].append(value)
                self.sensor_values[key].setText(f"{value:.2f} C")
            self.setpoints.append(setpoint)
            self.errors.append(error)
            self.signed_pwms.append(float(pwm if heat_cool else -pwm))
            self.proportional_pwms.append(self.proportional_output)
            self.integral_pwms.append(self.integral_output)
            self.requested_pwms.append(self.requested_output)
            self.raw_controller_pwms.append(self.raw_controller_output)

            self.temperature_value.setText(f"{temperature:.2f} C")
            self.pwm_value.setText(str(pwm))
            self.direction_value.setText("HEAT" if heat_cool else "COOL")
            self.time_value.setText(f"{time_seconds:.2f} s")
            self.error_value.setText(f"{error:.2f} C")
            self.current_setpoint_value.setText(f"{setpoint:.2f} C")
            oldest_time = time_seconds - WINDOW_DURATION_SECONDS
            while self.times and self.times[0] < oldest_time:
                self.times.popleft()
                for values in self.sensor_temperatures.values():
                    values.popleft()
                self.setpoints.popleft()
                self.errors.popleft()
                self.signed_pwms.popleft()
                self.proportional_pwms.popleft()
                self.integral_pwms.popleft()
                self.requested_pwms.popleft()
                self.raw_controller_pwms.popleft()

        # Refresh both plots after processing the available serial data.
        # Each trace reads the deque with its own CSV column name.
        for key, curve in self.sensor_curves.items():
            curve.setData(list(self.times), list(self.sensor_temperatures[key]))
        self.setpoint_curve.setData(list(self.times), list(self.setpoints))
        self.error_curve.setData(list(self.times), list(self.errors))
        self.pwm_curve.setData(list(self.times), list(self.signed_pwms))
        self.proportional_pwm_curve.setData(
            list(self.times), list(self.proportional_pwms)
        )
        self.integral_pwm_curve.setData(list(self.times), list(self.integral_pwms))
        self.requested_pwm_curve.setData(list(self.times), list(self.requested_pwms))
        self.raw_controller_curve.setData(list(self.times), list(self.raw_controller_pwms))

    def log_event(self, event):
        """Save control changes without splitting the continuous raw record."""
        if self.event_file is None:
            return
        record = dict(event=event, arduino_time_s=self.last_measurement_time,
                      host_time=datetime.now().astimezone().isoformat(),
                      controller=self.control_mode.currentText(), setpoint_C=self.setpoint,
                      kp=self.proportional_gain, ki=self.integral_gain,
                      wave_running=self.wave_running, output_stopped=self.output_stopped,
                      Ta_C=self.wave_mean_c, Tb_C=self.wave_amplitude_c,
                      period_s=self.wave_period_s, phase_origin_s=self.wave_origin_s,
                      segment_id=self.segment_id, feedforward_source=self.feedforward_source,
                      heating_chi=self.heating_chi_input.text(), cooling_chi=self.cooling_chi_input.text(),
                      ambient_C=self.ambient_input.text())
        self.event_file.write(json.dumps(record) + "\n")
        self.event_file.flush()

    def stop_output(self, checked=False):
        """Stop commands immediately but continue displaying and recording."""
        self.wave_running = False
        self.wave_origin_s = None
        self.output_stopped = True
        self.zero_integral(update_output=False)
        self.proportional_output = self.requested_output = self.applied_output = 0.0
        self.raw_controller_output = 0.0
        self.raw_controller_value.setText("0.00")
        self.proportional_pwm_value.setText("0.00")
        self.requested_pwm_value.setText("0.00")
        self.applied_pwm_value.setText("0")
        self.set_pwm_value(0)
        self.send_control_command(0, "HEAT")
        self.wave_status.setText("Output stopped; acquisition continues.")
        self.log_event("stop_zero_output")

    def compensation_changed(self):
        self.stop_output()
        try:
            self.ratio_value.setText(f"{self.cooling_ratio():.4f}")
        except ValueError as error:
            self.wave_status.setText(str(error))
        self.log_event("measured_compensation_changed")

    def cooling_ratio(self):
        """Measured static actuator scaling, used identically in P and PI."""
        heat = float(self.heating_chi_input.text())
        cool = float(self.cooling_chi_input.text())
        if not all(math.isfinite(v) and v > 0 for v in (heat, cool)):
            raise ValueError("Measured susceptibilities must be finite and positive.")
        return heat / cool

    def feedforward_ready(self):
        try:
            slope_feedforward(self.setpoint, float(self.ambient_input.text()),
                              float(self.heating_chi_input.text()), float(self.cooling_chi_input.text()))
            return True
        except ValueError:
            return False

    def load_feedforward_curve(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Measured steady-state curve", "", "CSV (*.csv)")
        if not path:
            return
        try:
            points = read_feedforward_curve(path)
        except (OSError, ValueError, KeyError) as error:
            QtWidgets.QMessageBox.warning(self, "Invalid curve", str(error))
            return
        self.stop_output()
        self.feedforward_points = points
        # Record contents as well as path so the experiment is reproducible.
        self.feedforward_source = str(Path(path).resolve())
        self.curve_label.setText(f"Measured curve: {path}; {points[0][0]:g}–{points[-1][0]:g} °C")
        self.log_event("measured_curve_loaded")
        self.event_file.write(json.dumps(dict(event="curve_points", points=points)) + "\n")
        self.event_file.flush()

    def start_waveform(self, checked=False):
        """Validate the whole requested range before allowing sine output."""
        try:
            if self.serial_failed:
                raise ValueError("Serial connection failed. Keep TEC power off and restart the GUI after reconnecting USB.")
            mean, amplitude, period = [float(w.text()) for w in
                                      (self.mean_input, self.amplitude_input, self.period_input)]
            if not all(math.isfinite(v) for v in (mean, amplitude, period)):
                raise ValueError("Settings must be finite numbers.")
            if amplitude < 0 or period < MINIMUM_PERIOD_S:
                raise ValueError("Amplitude must be nonnegative; period must be at least 100 s.")
            diagnostic = self.control_mode.currentText() in ("Raw PWM sine", "Heating-only PWM sine")
            ua, ub = float(self.ua_input.text()), float(self.ub_input.text())
            if diagnostic:
                diagnostic_pwm(self.control_mode.currentText(), 0, period, ua, ub)
            if not diagnostic and (mean-amplitude < MINIMUM_SETPOINT_C or mean+amplitude > MAXIMUM_SETPOINT_C):
                raise ValueError("Entire waveform must remain between 5 and 56 °C.")
            if self.control_mode.currentText() == "Manual":
                raise ValueError("Choose Open-loop feedforward, P-only, or PI first.")
            if self.latest_temperature is None or self.last_valid_host_time is None or time.monotonic()-self.last_valid_host_time > SERIAL_STALE_SECONDS:
                raise ValueError("Wait for fresh, safe TEC measurements before starting.")
            ambient, heat, cool = [float(w.text()) for w in
                                   (self.ambient_input, self.heating_chi_input, self.cooling_chi_input)]
            if not all(math.isfinite(v) for v in (ambient,heat,cool)) or min(heat,cool)<=0:
                raise ValueError("Room temperature must be finite and susceptibilities positive.")
            if self.control_mode.currentText() == "Open-loop feedforward":
                if not self.feedforward_ready():
                    raise ValueError("Check measured slopes and room temperature before the open-loop trial.")
                for endpoint in (mean-amplitude, mean+amplitude):
                    if abs(slope_feedforward(endpoint, ambient, heat, cool)) > PWM_LIMIT:
                        raise ValueError("Predicted feedforward exceeds the PWM limit; revise drive settings.")
                self.feedforward_source = "Measured slopes: S18.5 piecewise linear map"
        except ValueError as error:
            QtWidgets.QMessageBox.warning(self,"Cannot start sine",str(error))
            return
        # When applying settings to an active sine, keep its current phase.
        # Moving the mathematical origin changes frequency without jumping back
        # to phase zero, stopping output, or clearing the PI integral state.
        continuing = (self.wave_running and not self.output_stopped
                      and self.wave_origin_s is not None
                      and self.last_measurement_time is not None)
        new_origin = None
        if continuing:
            now_s = self.last_measurement_time
            elapsed_cycles = (now_s - self.wave_origin_s) / self.wave_period_s
            new_origin = now_s - elapsed_cycles * period
        else:
            self.stop_output()
        self.ratio_value.setText(f"{heat/cool:.4f}")
        self.wave_mean_c, self.wave_amplitude_c, self.wave_period_s = mean, amplitude, period
        self.diagnostic_ua, self.diagnostic_ub = ua, ub
        self.wave_running = True
        self.wave_origin_s = new_origin  # A fresh start uses the next sample as phase zero.
        self.output_stopped = False
        self.segment_id += 1
        self.setpoint = (sine_setpoint(self.last_measurement_time, new_origin,
                                      mean, amplitude, period)
                         if continuing else mean)
        self.wave_status.setText(f"Sine active: {mean-amplitude:g}–{mean+amplitude:g} °C, period {period:g} s. T1 is the analysis boundary.")
        if diagnostic:
            self.wave_status.setText(f"Raw PWM diagnostic: ua={ua:g}, ub={ub:g}, period {period:g} s; no compensation. Mean temperature is not controlled.")
        self.log_event("sine_start_or_settings_change")
        if continuing:
            self.log_event("sine_phase_continuous_settings_change")

    def update_diagnostic_control(self, time_seconds):
        """Apply raw PWM sine; neither diagnostic uses P/I or cooling scaling."""
        if self.wave_origin_s is None:
            self.stop_output()
            return
        requested = diagnostic_pwm(self.control_mode.currentText(),
                                   time_seconds-self.wave_origin_s, self.wave_period_s,
                                   self.diagnostic_ua, self.diagnostic_ub)
        self.proportional_output = self.integral_output = 0.0
        self.raw_controller_output = float("nan")
        self.requested_output = requested
        self.applied_output = float(round(requested))
        direction = "HEAT" if requested >= 0 else "COOL"
        self.set_pwm_value(abs(int(self.applied_output)))
        self.raw_controller_value.setText("N/A (raw diagnostic)")
        self.requested_pwm_value.setText(f"{requested:.2f}")
        self.applied_pwm_value.setText(f"{self.applied_output:.0f}")
        self.send_control_command(abs(int(self.applied_output)), direction)

    def update_feedforward_control(self):
        """Use the measured slope map without P or I temperature feedback."""
        try:
            requested = slope_feedforward(self.setpoint, float(self.ambient_input.text()),
                                          float(self.heating_chi_input.text()),
                                          float(self.cooling_chi_input.text()))
        except ValueError as error:
            self.stop_output()
            self.wave_status.setText(str(error))
            return
        applied=max(-PWM_LIMIT,min(PWM_LIMIT,requested))
        direction="HEAT" if applied>=0 else "COOL"
        pwm=int(round(abs(applied)))
        self.proportional_output=self.integral_output=0.0
        self.raw_controller_output = float("nan")  # Feedforward is not a raw P/PI command.
        self.raw_controller_value.setText("—")
        self.requested_output=requested
        self.applied_output=float(pwm if direction=="HEAT" else -pwm)
        self.proportional_pwm_value.setText("0.00")
        self.integral_pwm_value.setText("0.00")
        self.requested_pwm_value.setText(f"{requested:.2f}")
        self.applied_pwm_value.setText(f"{self.applied_output:.0f}")
        self.set_pwm_value(pwm)
        self.direction_switch.blockSignals(True)
        self.direction_switch.setChecked(direction=="HEAT")
        self.direction_switch.setText(direction)
        self.direction_switch.blockSignals(False)
        self.send_control_command(pwm,direction)

    def update_line_counts(self):
        """Count accepted samples and all ignored/rejected complete serial lines."""
        self.line_count_value.setText(
            f"Accepted: {self.accepted_lines} | Rejected: {self.rejected_lines}"
        )

    def closeEvent(self, event):
        """Turn the TEC off, then close files and the serial connection."""
        self.timer.stop()
        try:
            self.stop_output()
            # Do not flush the serial device: a disconnected USB driver may
            # block indefinitely. Writes already have a finite timeout.
        except (serial.SerialException, OSError):
            pass
        self.serial_port.close()
        self.csv_file.close()
        self.command_file.close()
        self.log_event("close_zero_output")
        self.event_file.close()
        event.accept()


def main():
    """Start the display application."""
    application = QtWidgets.QApplication(sys.argv)
    window = TemperatureWindow()
    window.resize(1400, 850)
    window.show()
    sys.exit(application.exec())


if __name__ == "__main__":
    main()
