"""
FirecrackerRunner

This module contains a stub documenting how a Firecracker microVM runner would be implemented.

Notes:
- Firecracker requires a Linux host with KVM available; not supported on macOS.
- A production implementation would create a minimal rootfs (or use overlay), configure a network namespace (or none), set cgroup limits, and launch a microVM using the Firecracker API.
- Input/outputs would be exchanged via virtiofs/9p or by mounting host files into the microVM image.

For local macOS development we do NOT implement Firecracker here. Use DockerSandboxRunner instead.
"""


def documentation():
    return __doc__
