import psutil
import platform
import socket
import time
from typing import Dict, Any, List, Tuple

try:
	import GPUtil  # type: ignore
	HAS_GPU = True
except Exception:  # pragma: no cover - optional dep
	HAS_GPU = False
	GPUtil = None  # type: ignore


_last_net_io = None
_last_time = None


def _bytes_to_human(n: float) -> str:
	# Convert bytes to human readable string
	units = ["B", "KB", "MB", "GB", "TB", "PB"]
	size = float(n)
	for unit in units:
		if size < 1024:
			return f"{size:.1f} {unit}"
		size /= 1024
	return f"{size:.1f} EB"


def get_os_info() -> Dict[str, str]:
	uname = platform.uname()
	return {
		"system": uname.system,
		"node": uname.node,
		"release": uname.release,
		"version": uname.version,
		"machine": uname.machine,
		"processor": uname.processor,
	}


def get_cpu_info() -> Dict[str, Any]:
	return {
		"physical_cores": psutil.cpu_count(logical=False) or 0,
		"total_cores": psutil.cpu_count(logical=True) or 0,
		"usage_percent": psutil.cpu_percent(interval=None),
		"per_core_percent": psutil.cpu_percent(interval=None, percpu=True),
		"freq_current_mhz": (psutil.cpu_freq().current if psutil.cpu_freq() else None),
	}


def get_memory_info() -> Dict[str, Any]:
	vm = psutil.virtual_memory()
	sm = psutil.swap_memory()
	return {
		"total": vm.total,
		"available": vm.available,
		"used": vm.used,
		"percent": vm.percent,
		"swap_total": sm.total,
		"swap_used": sm.used,
		"swap_percent": sm.percent,
	}


def get_disk_info() -> Dict[str, Any]:
	disks: List[Dict[str, Any]] = []
	for part in psutil.disk_partitions(all=False):
		try:
			usage = psutil.disk_usage(part.mountpoint)
			disks.append({
				"device": part.device,
				"mountpoint": part.mountpoint,
				"fstype": part.fstype,
				"total": usage.total,
				"used": usage.used,
				"percent": usage.percent,
			})
		except PermissionError:
			continue
	return {"disks": disks}


def get_gpu_info() -> List[Dict[str, Any]]:
	if not HAS_GPU:
		return []
	try:
		gpus = GPUtil.getGPUs()  # type: ignore[attr-defined]
		gpu_list: List[Dict[str, Any]] = []
		for g in gpus:
			gpu_list.append({
				"id": g.id,
				"name": g.name,
				"load_percent": round(g.load * 100, 1),
				"memory_total": g.memoryTotal * 1024 * 1024,
				"memory_used": g.memoryUsed * 1024 * 1024,
				"temperature": getattr(g, "temperature", None),
			})
		return gpu_list
	except Exception:
		return []


def get_network_info() -> Dict[str, Any]:
	global _last_net_io, _last_time
	now = time.time()
	net_io = psutil.net_io_counters()
	# Calculate speeds based on deltas
	tx_rate = rx_rate = None
	if _last_net_io is not None and _last_time is not None:
		delta_time = max(1e-6, now - _last_time)
		rx_rate = (net_io.bytes_recv - _last_net_io.bytes_recv) / delta_time
		tx_rate = (net_io.bytes_sent - _last_net_io.bytes_sent) / delta_time
	_last_net_io = net_io
	_last_time = now

	# IP detection (IPv4 preferred)
	ip_address = None
	addrs = psutil.net_if_addrs()
	for iface, entries in addrs.items():
		for e in entries:
			if getattr(e, 'family', None) == socket.AF_INET and not e.address.startswith("169.254."):
				ip_address = e.address
				break
		if ip_address:
			break

	return {
		"ip": ip_address,
		"bytes_sent": net_io.bytes_sent,
		"bytes_recv": net_io.bytes_recv,
		"tx_rate": tx_rate,
		"rx_rate": rx_rate,
	}


def get_process_thread_counts() -> Tuple[int, int]:
	processes = list(psutil.process_iter(attrs=["pid", "name", "num_threads"]))
	num_processes = len(processes)
	num_threads = sum(p.info.get("num_threads", 0) for p in processes)
	return num_processes, num_threads


def get_top_processes_by_cpu(limit: int = 5) -> List[Dict[str, Any]]:
	# First call to initialize cpu_percent measurement window
	for p in psutil.process_iter():
		try:
			p.cpu_percent(None)
		except Exception:
			continue
	time.sleep(0.1)
	procs: List[Tuple[float, Dict[str, Any]]] = []
	for p in psutil.process_iter(attrs=["pid", "name"]):
		try:
			cpu = p.cpu_percent(None)
			mem = p.memory_info().rss
			procs.append((cpu, {
				"pid": p.pid,
				"name": p.info.get("name") or str(p.pid),
				"cpu_percent": cpu,
				"memory_rss": mem,
			}))
		except Exception:
			continue
	procs.sort(key=lambda x: x[0], reverse=True)
	return [item[1] for item in procs[:limit]]


def snapshot() -> Dict[str, Any]:
	"""Return a snapshot of all key system metrics."""
	cpu = get_cpu_info()
	mem = get_memory_info()
	disk = get_disk_info()
	gpu = get_gpu_info()
	netw = get_network_info()
	procs, threads = get_process_thread_counts()
	return {
		"os": get_os_info(),
		"cpu": cpu,
		"memory": mem,
		"disk": disk,
		"gpu": gpu,
		"network": netw,
		"processes": procs,
		"threads": threads,
	}
