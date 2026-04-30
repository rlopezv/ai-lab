# Prerrequisitos

1. Windows con WSL2.
2. Ubuntu en WSL2.
3. Docker Desktop con integración WSL2.
4. Driver NVIDIA actualizado.
5. GPU visible en WSL2:

```bash
nvidia-smi
```

6. GPU visible desde Docker:

```bash
make check-gpu
```
