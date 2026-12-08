# 代码仅供参考 来自 https://github.com/langwan/make_gcode3mf
# 设备 工艺 材料 可以通过拓竹官方软件 导出得到json文件

import subprocess
from pathlib import Path

# 请根据本机实际地址修改
exe = Path(r"C:\Program Files\Bambu Studio\bambu-studio.exe")

model_base_path = Path(r"模型\打印模型").resolve()
output_base_path = Path(r"模型\切片").resolve()

# 机器预设
presets_path = Path(r"打印机预设").resolve()
printer_presets_paths = [
    presets_path / "设备" / "A1-0.6mm-无振动.json",
    presets_path / "设备" / "A1-0.4mm-无振动.json",]

# 材料预设
filament_presets_paths = [
    presets_path / "材料" / "Bambu PETG Basic.json",
    presets_path / "材料" / "Bambu PLA.json",  ]

# 工艺预设
process_presets_paths = [
    presets_path / "工艺" / "A1-0.6mm-0.30mm-无支撑-无裙边.json"]


def make_printer_preset_path(printer_preset_name:str):
    return presets_path / "设备" / f"{printer_preset_name}.json"
def make_prcess_preset_path(process_preset_name:str):
    return presets_path / "工艺" / f"{process_preset_name}.json"
def make_filament_preset_path(filament_preset_name:str):
    return presets_path / "材料" / f"{filament_preset_name}.json"
def make_model_path(model_name:str):
    return model_base_path / f"{model_name}.3mf"

def check_file_exists(file_path: str | Path):
    p = Path(file_path)
    if not p.is_file():
        raise FileNotFoundError(f"文件不存在：{p}")

def process(model_name: str, slice_index:int, bed_name:str, bed_value:str, output_name:str, process_preset_name:str, filament_names:list[str], printer_preset_name:str):
    model = make_model_path(model_name)
    printer_preset = make_printer_preset_path(printer_preset_name)
   
    process_preset = make_prcess_preset_path(process_preset_name)
    output_dir = output_base_path / f"{output_name}"
    filament_presets = [make_filament_preset_path(filament_name) for filament_name in filament_names]
    
    check_file_exists(printer_preset)
    check_file_exists(process_preset)


    out_file = Path(str(output_dir / f"{output_name}.gcode.3mf"))
    # 取父目录
    out_dir = out_file.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
            exe,
            "--slice", str(slice_index),
            "--curr-bed-type", bed_value,
            "--load-settings", f"{printer_preset};{process_preset}",
            "--load-filaments", ";".join(str(preset) for preset in filament_presets),
            "--export-3mf", str(output_dir / f"{output_name}_{printer_preset_name}_{process_preset_name}_{bed_name}.gcode.3mf"),
            "-min-save",
            "--export-settings", str(output_dir / f"{output_name}_{printer_preset_name}_{process_preset_name}_{bed_name}.settings.json"),
            str(model),
        
        ]
    print("cmd", cmd)
    result = subprocess.run(
        cmd,
        capture_output=True, 
        text=True
    )
    print("stdout:", result.stdout)
    print("stderr:", result.stderr)
    print("retcode:", result.returncode)


jobs = {
    "立方体":
    {
        "model_name": "立方体",
        "slice_index": 1,
        "process_name": "单材料-无支撑",
        "filament_names": ["Bambu PETG Basic"],
    },
}

bed_names = {
    "纹理PEI打印板" : "Textured PEI Plate",
    "增稳低温打印板" : "Supertack Plate",
}

machine_names = {
     "A1-0.4mm-无振动" : "A1-0.4mm",
     "A1-0.6mm-无振动": "A1-0.6mm",
    "X2D-0.4mm": "X2D-0.4mm",
}



def process_job(job_name:str):
    job = jobs[job_name]
    for bed_name, bed_value in bed_names.items():
        for machine_name, machine_value in machine_names.items():
            print("设备", machine_name)
            process_preset_name = f"{machine_value}-{job["process_name"]}" 
            process(
                model_name=job["model_name"],
                slice_index=job["slice_index"],
                bed_name=bed_name,
                bed_value=bed_value,
                output_name=job_name,
                process_preset_name=process_preset_name,
                filament_names=job["filament_names"],
                printer_preset_name=machine_name,
            )

process_job("立方体")