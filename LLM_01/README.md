# LLM Basic Implementation & Training

This folder contains notebooks focused on building and training a "Mini GPT" / Custom LLM from scratch using PyTorch. The progression goes from basic functional definitions of a Transformer to a fully structured PyTorch Module implementation capable of text generation.

## Notebooks Overview

### 1. `01_LLM_basic.ipynb`
This notebook walks through the functional implementation of the fundamental building blocks of a Transformer model. It covers:
- **Embedding Layer** (`embed`)
- **Positional Encoding** (`positional_encoding`)
- **Layer Normalization** (`layer_norm`)
- **Multi-Head Attention** (`multi_head_attention`)
- **Feed-Forward Network** (`FFN`)
- **Transformer Block** (`transformer_block`)
- **Loss Function & Generation** (`loss_fn`, `generate` and `softmax`)

### 2. `02_training_llm_01.ipynb`
This notebook refactors the basic functional components into proper Object-Oriented PyTorch Neural Network modules (`nn.Module`). It establishes the architecture for a "MiniGPT" model and includes training and advanced generation mechanics:
- Modularized `PositionalEncoding`, `MultiHeadAttention`, `FFN`, and `TransformerBlock` classes.
- The cohesive `MiniGPT` model class assembling the transformer layers.
- Data batching sequences (`get_batch`).
- Advanced text generation techniques including **temperature scaling**, **top-k sampling**, and **top-p (nucleus) sampling**.

## Purpose
These notebooks serve as an applied end-to-end tutorial on architecting, structuring, and training a decoder-only Transformer model entirely from the ground up.
