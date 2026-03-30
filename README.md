# Apple ML SHARP Local Toolkit / Apple ML SHARP 本地工具包

[![Project Page](https://img.shields.io/badge/Project-Page-green)](https://apple.github.io/ml-sharp/)
[![arXiv](https://img.shields.io/badge/arXiv-2512.10685-b31b1b.svg)](https://arxiv.org/abs/2512.10685)

This README is bilingual. English comes first, followed by Simplified Chinese.

本 README 为中英双语版本。前半部分为英文，后半部分为简体中文。

- [English](#english)
- [简体中文](#简体中文)

![](data/teaser.jpg)

## English

### Overview

This repository is a local, usability-focused wrapper around Apple's SHARP research release for monocular view synthesis. It keeps the original inference code and model format while adding a simpler workflow for batch conversion and a lightweight desktop GUI on macOS.

SHARP generates a 3D Gaussian Splat representation from a single input image in under a second on supported hardware. The generated `.ply` files can then be rendered in compatible 3D Gaussian Splat viewers or used for downstream experimentation.

### What This Repo Adds

Compared with the upstream research code, this repository is organized around practical local usage:

- `sharp` CLI for model inference and rendering
- `run_mlsharp.py` for quick batch conversion from files or folders
- `gui_mlsharp.py` for drag-and-drop desktop usage on macOS
- `MLSharp-Converter.app` as a bundled app wrapper

### Project Structure

```text
.
├── src/                    # Python package for the SHARP model and CLI
├── data/                   # Images used by the repo documentation
├── run_mlsharp.py          # Local batch wrapper
├── gui_mlsharp.py          # Tk desktop GUI with drag-and-drop
├── MLSharp-Converter.app   # App wrapper for local desktop use
├── sharp_2572gikvuh.pt     # Local model checkpoint
└── README.md
```

### Requirements

- Python 3.13
- `pip` or `conda`
- PyTorch-compatible hardware
- CUDA GPU for video rendering
- macOS if you want to use the bundled GUI/app workflow

Inference works on CPU, CUDA, and Apple Silicon MPS. Rendering camera trajectories currently requires CUDA.

### Installation

Create and activate an environment:

```bash
conda create -n sharp python=3.13
conda activate sharp
```

Install dependencies:

```bash
pip install -r requirements.txt
```

If you want to use the GUI, install the drag-and-drop dependency as well:

```bash
pip install tkinterdnd2
```

Verify the CLI is available:

```bash
sharp --help
```

### Model Checkpoint

The CLI can download the official checkpoint automatically on first use. This repository also includes a local checkpoint named `sharp_2572gikvuh.pt`.

If you want to download the model manually:

```bash
wget https://ml-site.cdn-apple.com/models/sharp/sharp_2572gikvuh.pt
```

### Usage

#### 1. Use the official CLI

Run prediction on a folder of input images:

```bash
sharp predict -i /path/to/input/images -o /path/to/output/gaussians
```

Use a specific checkpoint:

```bash
sharp predict -i /path/to/input/images -o /path/to/output/gaussians -c sharp_2572gikvuh.pt
```

Render trajectories from predicted gaussians:

```bash
sharp predict -i /path/to/input/images -o /path/to/output/gaussians --render
sharp render -i /path/to/output/gaussians -o /path/to/output/renderings
```

#### 2. Use the local batch helper

`run_mlsharp.py` accepts one or more files or folders, extracts valid images, and writes results into sibling output directories:

```bash
python run_mlsharp.py /path/to/image.jpg
python run_mlsharp.py /path/to/folder
python run_mlsharp.py /path/to/image1.png /path/to/folder2
```

By default it creates output folders like:

- `/path/to/image_mlsharp/`
- `/path/to/folder_mlsharp/`

#### 3. Use the desktop GUI

Launch the GUI:

```bash
python gui_mlsharp.py
```

The GUI supports:

- selecting files and folders
- drag and drop
- input preview
- batch conversion progress
- exporting generated `.ply` models to a folder you choose

### Local Configuration Notes

The local helper scripts are currently customized for a specific workstation layout:

- `run_mlsharp.py` assumes the repo lives at `~/Documents/applemrsharp`
- `gui_mlsharp.py` assumes the repo lives at `~/Documents/applemrsharp`
- both scripts assume the conda environment is at `~/miniconda3/envs/sharp`
- both scripts default to the local checkpoint `sharp_2572gikvuh.pt`

If your paths differ, update these constants before using the helper scripts:

- `REPO_DIR`
- `CONDA_PREFIX`
- `MODEL_PATH`

The core `sharp` CLI itself is more portable and should be preferred when setting up a new machine.

### Output

The generated results are 3D Gaussian Splat `.ply` files compatible with public 3DGS renderers.

The repository follows the OpenCV camera convention:

- `x`: right
- `y`: down
- `z`: forward

The scene center is roughly at `(0, 0, +z)`. Some third-party renderers may require a scale or transform adjustment to recenter the result.

### Known Limitations

- Trajectory rendering currently requires CUDA
- The GUI helpers are tailored to a local macOS setup
- GUI drag-and-drop requires `tkinterdnd2`

### Upstream Research

This project accompanies the research paper _Sharp Monocular View Synthesis in Less Than a Second_ by Lars Mescheder, Wei Dong, Shiwei Li, Xuyang Bai, Marcel Santos, Peiyun Hu, Bruno Lecouat, Mingmin Zhen, Amaël Delaunoy, Tian Fang, Yanghai Tsin, Stephan Richter, and Vladlen Koltun.

Project page:

- [https://apple.github.io/ml-sharp/](https://apple.github.io/ml-sharp/)

Paper:

- [https://arxiv.org/abs/2512.10685](https://arxiv.org/abs/2512.10685)

### Citation

If you use SHARP in research or derived tooling, cite:

```bibtex
@inproceedings{Sharp2025:arxiv,
  title      = {Sharp Monocular View Synthesis in Less Than a Second},
  author     = {Lars Mescheder and Wei Dong and Shiwei Li and Xuyang Bai and Marcel Santos and Peiyun Hu and Bruno Lecouat and Mingmin Zhen and Ama\"{e}l Delaunoy and Tian Fang and Yanghai Tsin and Stephan R. Richter and Vladlen Koltun},
  journal    = {arXiv preprint arXiv:2512.10685},
  year       = {2025},
  url        = {https://arxiv.org/abs/2512.10685},
}
```

### Acknowledgements

See [ACKNOWLEDGEMENTS](ACKNOWLEDGEMENTS) for upstream open-source dependencies and credits.

### License

Review [LICENSE](LICENSE) before using the repository code and [LICENSE_MODEL](LICENSE_MODEL) before using the released model assets.

## 简体中文

### 项目简介

这个仓库是在 Apple 官方 SHARP 单目视角合成研究代码基础上，做的一层更偏本地使用体验的封装。它保留了原始推理代码和模型格式，同时增加了更方便的批量处理流程，以及一个适合 macOS 的轻量桌面 GUI。

SHARP 可以从单张图片快速生成 3D Gaussian Splat 表示。在支持的硬件上，推理速度可以做到亚秒级。生成的 `.ply` 文件可以导入兼容的 3D Gaussian Splat 查看器，或者继续用于你自己的实验和后处理流程。

### 这个仓库额外提供了什么

相比上游研究代码，这个仓库更强调日常本地使用：

- `sharp` 命令行工具，用于模型推理和渲染
- `run_mlsharp.py`，用于快速批量转换文件或文件夹
- `gui_mlsharp.py`，用于 macOS 下拖拽式桌面操作
- `MLSharp-Converter.app`，用于本地桌面启动的应用包装

### 项目结构

```text
.
├── src/                    # SHARP 模型与 CLI 的 Python 包
├── data/                   # 文档中使用的图片资源
├── run_mlsharp.py          # 本地批处理包装脚本
├── gui_mlsharp.py          # 支持拖拽的 Tk GUI
├── MLSharp-Converter.app   # 本地桌面应用包装
├── sharp_2572gikvuh.pt     # 本地模型权重
└── README.md
```

### 环境要求

- Python 3.13
- `pip` 或 `conda`
- 可运行 PyTorch 的硬件环境
- 如果要渲染视频轨迹，需要 CUDA GPU
- 如果要使用 GUI 或 `.app` 包装，建议使用 macOS

推理本身支持 CPU、CUDA 和 Apple Silicon MPS。相机轨迹渲染目前要求 CUDA。

### 安装

创建并激活环境：

```bash
conda create -n sharp python=3.13
conda activate sharp
```

安装依赖：

```bash
pip install -r requirements.txt
```

如果你要使用 GUI，还需要安装拖拽依赖：

```bash
pip install tkinterdnd2
```

验证 CLI 是否可用：

```bash
sharp --help
```

### 模型权重

CLI 在首次运行时可以自动下载官方权重。当前仓库里也已经包含了一个本地权重文件 `sharp_2572gikvuh.pt`。

如果你想手动下载模型：

```bash
wget https://ml-site.cdn-apple.com/models/sharp/sharp_2572gikvuh.pt
```

### 使用方式

#### 1. 使用官方 CLI

对一个输入图片目录进行推理：

```bash
sharp predict -i /path/to/input/images -o /path/to/output/gaussians
```

指定本地权重：

```bash
sharp predict -i /path/to/input/images -o /path/to/output/gaussians -c sharp_2572gikvuh.pt
```

从预测结果渲染轨迹：

```bash
sharp predict -i /path/to/input/images -o /path/to/output/gaussians --render
sharp render -i /path/to/output/gaussians -o /path/to/output/renderings
```

#### 2. 使用本地批处理脚本

`run_mlsharp.py` 支持接收一个或多个文件/文件夹，自动提取有效图片，并把输出写到相邻目录：

```bash
python run_mlsharp.py /path/to/image.jpg
python run_mlsharp.py /path/to/folder
python run_mlsharp.py /path/to/image1.png /path/to/folder2
```

默认会创建类似这样的输出目录：

- `/path/to/image_mlsharp/`
- `/path/to/folder_mlsharp/`

#### 3. 使用桌面 GUI

启动 GUI：

```bash
python gui_mlsharp.py
```

GUI 支持：

- 选择文件和文件夹
- 拖拽导入
- 输入图片预览
- 批量转换进度显示
- 将生成的 `.ply` 模型导出到指定目录

### 本地配置说明

当前这套本地辅助脚本针对某台机器的目录结构做了定制：

- `run_mlsharp.py` 默认仓库目录是 `~/Documents/applemrsharp`
- `gui_mlsharp.py` 默认仓库目录是 `~/Documents/applemrsharp`
- 两个脚本默认 conda 环境在 `~/miniconda3/envs/sharp`
- 两个脚本默认使用本地权重 `sharp_2572gikvuh.pt`

如果你的目录结构不同，使用前请先修改这些常量：

- `REPO_DIR`
- `CONDA_PREFIX`
- `MODEL_PATH`

如果是在新机器上部署，优先使用更通用的 `sharp` CLI 会更稳妥。

### 输出说明

生成结果是兼容公开 3DGS 渲染器的 3D Gaussian Splat `.ply` 文件。

仓库使用 OpenCV 坐标约定：

- `x`：向右
- `y`：向下
- `z`：向前

场景中心大致位于 `(0, 0, +z)`。部分第三方渲染器可能需要做额外缩放或坐标变换，才能把结果正确居中。

### 已知限制

- 轨迹渲染目前需要 CUDA
- GUI 辅助脚本更偏向本地 macOS 环境
- GUI 拖拽功能依赖 `tkinterdnd2`

### 上游研究信息

这个项目对应的研究论文是 _Sharp Monocular View Synthesis in Less Than a Second_，作者包括 Lars Mescheder、Wei Dong、Shiwei Li、Xuyang Bai、Marcel Santos、Peiyun Hu、Bruno Lecouat、Mingmin Zhen、Amaël Delaunoy、Tian Fang、Yanghai Tsin、Stephan Richter 和 Vladlen Koltun。

项目主页：

- [https://apple.github.io/ml-sharp/](https://apple.github.io/ml-sharp/)

论文地址：

- [https://arxiv.org/abs/2512.10685](https://arxiv.org/abs/2512.10685)

### 引用

如果你在研究或衍生工具中使用了 SHARP，请引用：

```bibtex
@inproceedings{Sharp2025:arxiv,
  title      = {Sharp Monocular View Synthesis in Less Than a Second},
  author     = {Lars Mescheder and Wei Dong and Shiwei Li and Xuyang Bai and Marcel Santos and Peiyun Hu and Bruno Lecouat and Mingmin Zhen and Ama\"{e}l Delaunoy and Tian Fang and Yanghai Tsin and Stephan R. Richter and Vladlen Koltun},
  journal    = {arXiv preprint arXiv:2512.10685},
  year       = {2025},
  url        = {https://arxiv.org/abs/2512.10685},
}
```

### 致谢

上游依赖与致谢信息见 [ACKNOWLEDGEMENTS](ACKNOWLEDGEMENTS)。

### 许可证

使用仓库代码前请先阅读 [LICENSE](LICENSE)，使用模型文件前请先阅读 [LICENSE_MODEL](LICENSE_MODEL)。
