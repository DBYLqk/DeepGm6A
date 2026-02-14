# DeepGm6A: A Deep Learning Framework for m6A Site Prediction in Plants

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0%2B-ee4c2c)](https://pytorch.org/)

**DeepGm6A** is a state-of-the-art deep learning tool designed for the precise identification of N6-methyladenosine (m6A) sites in plant genomes (e.g., *Arabidopsis thaliana*, *Rice*, etc.).

Unlike traditional methods (e.g., SRAMP), DeepGm6A leverages **Dilated Residual Convolutions** to capture long-range sequence dependencies and integrates **Multi-Instance Learning (MIL)** to handle isoform-level ambiguity, achieving superior performance in both precision and recall.

---

## 🚀 Key Features

* **Novel Architecture**: Replaces heavy Transformers with efficient Dilated Residual Conv1D blocks.
* **High Accuracy**: Outperforms existing tools (e.g., deepSRAMP, BERMP) on benchmark plant datasets.
* **User-Friendly**: Provides a simple command-line interface for both training and prediction.
* **Cross-Species**: Pre-trained models available for multiple plant species.

---

## 🛠️ Installation

### Option 1: Install from Source (Recommended)

This method ensures you have the latest version and all dependencies configured correctly via Conda.

```bash
# 1. Clone the repository
git clone https://github.com/DBYLqk/DeepGm6A.git
cd DeepGm6A

# 2. Create the environment using the provided config
conda env create -f env.yml

# 3. Activate the environment
conda activate DeepGm6A

# 4. Finalize installation
pip install -e .
```

### Option 2: Manual Installation

If you prefer to manage dependencies yourself:

```bash
pip install torch pandas numpy scikit-learn tqdm joblib matplotlib seaborn
pip install .
```

---

## 📖 Usage

DeepGm6A provides two main modes: `predict` (for identifying sites) and `train` (for building new models).

### 1. Prediction

Predict m6A sites from a FASTA sequence using a pre-trained model.

```bash
deepgm6a predict \
    --fasta examples/test_seq.fa \
    --model weights/arabidopsis_model.pt \
    --out results/prediction.csv \
    --db /path/to/blast_db \
    --blast /path/to/blast_bin
```

**Arguments:**
* `--fasta`: Path to the input RNA/DNA sequence file (FASTA format).
* `--model`: Path to the trained model weights (check the `weights/` folder).
* `--out`: Path to save the prediction results (CSV format).
* `--db`: (Optional) Path to BLAST database for homology search.
* `--blast`: (Optional) Path to NCBI BLAST+ executables.

### 2. Training

Train a new DeepGm6A model on your own dataset.

```bash
python -m deepgm6a.train \
    --data data/training_set.csv \
    --out weights/my_new_model.pt \
    --epochs 50 \
    --batch_size 64
```

**Arguments:**
* `--data`: Path to the training data (CSV format with sequence and labels).
* `--out`: Path to save the trained model.
* `--epochs`: Number of training epochs (default: 30).

---

## 📂 Project Structure

```text
DeepGm6A/
├── deepgm6a/          # Source code
│   ├── model.py       # Model architecture (Dilated ResNet)
│   ├── train.py       # Training logic
│   ├── predict.py     # Inference logic
│   └── ...
├── weights/           # Pre-trained models (e.g., Arabidopsis, Rice)
├── data/              # Example datasets
├── env.yml            # Conda environment configuration
├── setup.py           # Installation script
├── LICENSE            # MIT License
└── README.md          # This file
```

---

## 🔗 Citation

If you use DeepGm6A in your research, please cite our paper:

```bibtex
@article{DeepGm6A2026,
  title={DeepGm6A: A Deep Learning Framework for Plant m6A Prediction},
  author={Your Name and Collaborators},
  journal={Journal Name (e.g., Bioinformatics)},
  year={2026},
  volume={xx},
  pages={xx-xx}
}
```

---

## 📧 Contact

If you have any questions or suggestions, please feel free to create an issue or contact:

* **Author**: DBYLqk
* **Email**: dabaiyanglqk@163.com
* **GitHub Issues**: [https://github.com/DBYLqk/DeepGm6A/issues](https://github.com/DBYLqk/DeepGm6A/issues)

---

**License**: This project is licensed under the MIT License.
