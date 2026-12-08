# Run Python in a Slurm allocation

Prepare the project environment before submission. From the project directory
in the job script, use the project interpreter explicitly:

```bash
cd /path/to/project
srun .venv/bin/python my_script.py --input input.dat --output output.dat
```

The environment's base interpreter must be reachable from compute nodes. If
it came from an Lmod module, load that module in the job when needed. When
diagnosing an import or interpreter mismatch, record the interpreter path and
relevant package versions from inside the job. Use `byu-orc-slurm` for
allocation and submission decisions.

## GPU frameworks

1. Check which Python and CUDA builds the framework supports. For PyTorch,
   TensorFlow, and similar frameworks, consult the current installation guide
   for the version the project needs.
2. Check the driver with `nvidia-smi` inside an allocation for the relevant
   hardware.
3. Install a compatible build into the project environment and request the
   required GPUs in the job script.
4. Check that the framework detects the devices assigned to the job before
   starting a full run.
