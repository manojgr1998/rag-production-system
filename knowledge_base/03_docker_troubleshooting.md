# Docker Architecture Mismatch on Apple Silicon
A critical deployment error occurs when building Docker images on an Apple Silicon Mac (M1/M2/M3) and deploying to cloud servers.

## The Error
Azure App Services expect the `amd64` architecture. If you run a standard `docker build` on a modern Mac, it defaults to `arm64`. Azure will attempt to run the container, fail, and enter a continuous retry loop that rapidly drains the daily CPU quota. The logs will often show `exec format error`.

## The Fix
You must explicitly force Docker to build for the AMD64 architecture using the `--platform` flag:
`docker build --platform linux/amd64 -t your-dockerhub-username/repo-name:tag .`