# Step-by-Step Transformer Components

This folder contains a series of notebooks dedicated to breaking down and explaining the core foundational concepts of the Transformer architecture. Each notebook focuses intensely on the intuition and mathematical mechanics behind a single component, making it an excellent resource for learning how modern LLMs understand and process sequences.

## Notebooks Overview

### 1. `01_word_embedding.ipynb`
Explains how text is represented mathematically.
- Discusses custom vocabulary creation and tokenization.
- Analyzes the limitations of Sparse One-Hot Encoding.
- Introduces Dense Embeddings, visualizing how characters map to dense vectors in multi-dimensional space, and how this space provides semantic meaning.

### 2. `02_positional_encoding.ipynb`
Addresses the lack of sequential awareness in standard embeddings.
- Explains the core Transformer intuition of Positional Encoding.
- Implements and visualizes the Sinusoidal formula (Sine for even indices, Cosine for odd indices) to inject order into tokens.

### 3. `03_Self_attention.ipynb`
Focuses on the mechanism that allows tokens to talk to each other.
- Introduces the Query (Q), Key (K), and Value (V) matrices.
- Mathematically explains and implements the Self-Attention formula: `Attention(Q, K, V) = softmax(QKᵀ / √d)V`.

### 4. `04_Multi_head_self_attention.ipynb`
Expands Self-Attention into multiple parallel representation subspaces.
- Explains the intuition behind "Multi-Head" (e.g., Head 1 for local context, Head 2 for long-range, etc.).
- Covers splitting embeddings, generating attention per head, concatenating outputs, and projecting them.
- Details the Feed-Forward Network (FFN), emphasizing its token-independent transformation role post-attention using a linear-expand -> activation (GELU/ReLU) -> linear-compress architecture.

### 5. `05_Fully_connected_NN.ipynb`
Explores the application of deep fully connected neural networks as the final component of the transformer blocks or prediction heads.

## Purpose
This collection is designed to build intuition. Before training a full model, these notebooks ensure a deep, mathematically sound understanding of every layer's theoretical purpose in a modern LLM.
