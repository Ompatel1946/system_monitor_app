from typing import List, Dict, Any, Optional
import csv
import time

from PyQt5 import QtWidgets, QtCore
import pyqtgraph as pg

from . import system_info


class MonitorWindow(QtWidgets.QMainWindow):
	UPDATE_MS = 1000
	MAX_POINTS = 120  # 2 minutes at 1s

	def __init__(self, parent=None):
		super().__init__(parent)
		self.setWindowTitle("System Monitor Application")
		self.resize(1100, 700)

		self._dark_mode = True
		self._cpu_data: List[float] = []
		self._time_data: List[float] = []
		self._start_time = time.time()

		self._build_ui()
		self._apply_theme()

		self._timer = QtCore.QTimer(self)
		self._timer.timeout.connect(self.refresh)
		self._timer.start(self.UPDATE_MS)

		# initial populate
		self.refresh()

	def _build_ui(self) -> None:
		central = QtWidgets.QWidget(self)
		self.setCentralWidget(central)

		main_layout = QtWidgets.QVBoxLayout(central)

		# Controls: refresh, theme toggle, export
		controls_layout = QtWidgets.QHBoxLayout()
		self.refresh_btn = QtWidgets.QPushButton("Refresh Now")
		self.refresh_btn.clicked.connect(self.refresh)
		self.theme_btn = QtWidgets.QPushButton("Toggle Theme")
		self.theme_btn.clicked.connect(self.toggle_theme)
		self.export_btn = QtWidgets.QPushButton("Export Snapshot CSV")
		self.export_btn.clicked.connect(self.export_csv)
		controls_layout.addWidget(self.refresh_btn)
		controls_layout.addWidget(self.theme_btn)
		controls_layout.addWidget(self.export_btn)
		controls_layout.addStretch(1)

		main_layout.addLayout(controls_layout)

		# Grid for metrics
		grid = QtWidgets.QGridLayout()
		row = 0

		# CPU Box
		self.cpu_group = QtWidgets.QGroupBox("CPU")
		cpu_layout = QtWidgets.QVBoxLayout(self.cpu_group)
		self.cpu_label = QtWidgets.QLabel("CPU: -- %")
		cpu_layout.addWidget(self.cpu_label)
		self.plot_widget = pg.PlotWidget()
		self.plot_widget.setBackground(None)
		self.plot_widget.showGrid(x=True, y=True, alpha=0.3)
		self.plot_widget.setLabel("left", "CPU %")
		self.plot_widget.setLabel("bottom", "Time (s)")
		self.cpu_curve = self.plot_widget.plot([], [], pen=pg.mkPen(color=(0, 170, 255), width=2))
		cpu_layout.addWidget(self.plot_widget)
		grid.addWidget(self.cpu_group, row, 0, 2, 2)

		# RAM Box
		self.ram_group = QtWidgets.QGroupBox("Memory (RAM)")
		ram_layout = QtWidgets.QVBoxLayout(self.ram_group)
		self.ram_label = QtWidgets.QLabel("RAM: -- / -- (--%)")
		ram_layout.addWidget(self.ram_label)
		grid.addWidget(self.ram_group, row, 2)

		# Disk Box
		self.disk_group = QtWidgets.QGroupBox("Disk")
		disk_layout = QtWidgets.QVBoxLayout(self.disk_group)
		self.disk_label = QtWidgets.QLabel("Disk: --")
		disk_layout.addWidget(self.disk_label)
		grid.addWidget(self.disk_group, row, 3)

		row += 1

		# GPU Box
		self.gpu_group = QtWidgets.QGroupBox("GPU")
		gpu_layout = QtWidgets.QVBoxLayout(self.gpu_group)
		self.gpu_label = QtWidgets.QLabel("GPU: N/A")
		gpu_layout.addWidget(self.gpu_label)
		grid.addWidget(self.gpu_group, row, 2)

		# Network Box
		self.net_group = QtWidgets.QGroupBox("Network")
		net_layout = QtWidgets.QVBoxLayout(self.net_group)
		self.net_label = QtWidgets.QLabel("IP: -- | Up: -- | Down: --")
		net_layout.addWidget(self.net_label)
		grid.addWidget(self.net_group, row, 3)

		main_layout.addLayout(grid)

		# Processes/Threads and Top processes
		bottom_layout = QtWidgets.QHBoxLayout()
		self.proc_group = QtWidgets.QGroupBox("Processes/Threads")
		proc_layout = QtWidgets.QVBoxLayout(self.proc_group)
		self.proc_label = QtWidgets.QLabel("Processes: -- | Threads: --")
		proc_layout.addWidget(self.proc_label)
		bottom_layout.addWidget(self.proc_group, 1)

		self.top_group = QtWidgets.QGroupBox("Top 5 Processes by CPU")
		top_layout = QtWidgets.QVBoxLayout(self.top_group)
		self.top_table = QtWidgets.QTableWidget(0, 4)
		self.top_table.setHorizontalHeaderLabels(["PID", "Name", "CPU %", "RSS"])
		self.top_table.horizontalHeader().setStretchLastSection(True)
		self.top_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
		self.top_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
		top_layout.addWidget(self.top_table)
		bottom_layout.addWidget(self.top_group, 2)

		main_layout.addLayout(bottom_layout)

	def _apply_theme(self) -> None:
		if self._dark_mode:
			pg.setConfigOption('background', 'k')
			pg.setConfigOption('foreground', 'w')
			self.setStyleSheet("")
		else:
			pg.setConfigOption('background', 'w')
			pg.setConfigOption('foreground', 'k')
			self.setStyleSheet("")

	def toggle_theme(self) -> None:
		self._dark_mode = not self._dark_mode
		self._apply_theme()

	def export_csv(self) -> None:
		data = system_info.snapshot()
		filename, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Save Snapshot", "system_snapshot.csv", "CSV Files (*.csv)")
		if not filename:
			return
		# Flatten a subset for CSV
		rows = []
		rows.append(["cpu_usage_percent", data["cpu"]["usage_percent"]])
		rows.append(["memory_used", data["memory"]["used"]])
		rows.append(["memory_total", data["memory"]["total"]])
		rows.append(["network_ip", data["network"].get("ip")])
		rows.append(["processes", data["processes"]])
		rows.append(["threads", data["threads"]])
		with open(filename, "w", newline="", encoding="utf-8") as f:
			writer = csv.writer(f)
			writer.writerow(["key", "value"])
			writer.writerows(rows)

	def refresh(self) -> None:
		# CPU
		cpu = system_info.get_cpu_info()
		cpu_percent = float(cpu.get("usage_percent") or 0.0)
		self.cpu_label.setText(
			f"CPU: {cpu_percent:.1f}% | Cores: {cpu.get('physical_cores')}/{cpu.get('total_cores')} | Freq: {cpu.get('freq_current_mhz') or '-'} MHz"
		)
		# Update plot data
		elapsed = time.time() - self._start_time
		self._time_data.append(elapsed)
		self._cpu_data.append(cpu_percent)
		if len(self._time_data) > self.MAX_POINTS:
			self._time_data = self._time_data[-self.MAX_POINTS:]
			self._cpu_data = self._cpu_data[-self.MAX_POINTS:]
		self.cpu_curve.setData(self._time_data, self._cpu_data)

		# Memory
		mem = system_info.get_memory_info()
		used = mem["used"]
		total = mem["total"]
		self.ram_label.setText(
			f"RAM: {system_info._bytes_to_human(used)} / {system_info._bytes_to_human(total)} ({mem['percent']:.1f}%)"
		)

		# Disk (summary of first disk)
		disks = system_info.get_disk_info().get("disks", [])
		if disks:
			first = disks[0]
			self.disk_label.setText(
				f"{first['mountpoint']} - {system_info._bytes_to_human(first['used'])} / {system_info._bytes_to_human(first['total'])} ({first['percent']}%)"
			)
		else:
			self.disk_label.setText("Disk: N/A")

		# GPU (first GPU)
		gpus = system_info.get_gpu_info()
		if gpus:
			g = gpus[0]
			mem_used = system_info._bytes_to_human(g["memory_used"]) if g.get("memory_used") else "-"
			mem_total = system_info._bytes_to_human(g["memory_total"]) if g.get("memory_total") else "-"
			temp = f" | Temp: {g['temperature']}°C" if g.get("temperature") is not None else ""
			self.gpu_label.setText(
				f"{g['name']} | Load: {g['load_percent']}% | Mem: {mem_used} / {mem_total}{temp}"
			)
		else:
			self.gpu_label.setText("GPU: N/A")

		# Network
		netw = system_info.get_network_info()
		rx = netw.get("rx_rate")
		tx = netw.get("tx_rate")
		rx_s = system_info._bytes_to_human(rx) + "/s" if rx is not None else "--"
		tx_s = system_info._bytes_to_human(tx) + "/s" if tx is not None else "--"
		self.net_label.setText(
			f"IP: {netw.get('ip') or '--'} | Up: {tx_s} | Down: {rx_s}"
		)

		# Processes / Threads
		procs, threads = system_info.get_process_thread_counts()
		self.proc_label.setText(f"Processes: {procs} | Threads: {threads}")

		# Top processes
		top = system_info.get_top_processes_by_cpu(limit=5)
		self.top_table.setRowCount(len(top))
		for row, p in enumerate(top):
			self.top_table.setItem(row, 0, QtWidgets.QTableWidgetItem(str(p.get("pid"))))
			self.top_table.setItem(row, 1, QtWidgets.QTableWidgetItem(str(p.get("name"))))
			self.top_table.setItem(row, 2, QtWidgets.QTableWidgetItem(f"{p.get('cpu_percent', 0):.1f}"))
			self.top_table.setItem(row, 3, QtWidgets.QTableWidgetItem(system_info._bytes_to_human(p.get("memory_rss", 0))))


def run_app() -> None:
	app = QtWidgets.QApplication([])
	win = MonitorWindow()
	win.show()
	app.exec_()
