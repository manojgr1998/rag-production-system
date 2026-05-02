# Azure App Service (Free Tier) Infrastructure Limits
When deploying a containerized Gen AI application to the Azure F1 (Free) Tier, developers must carefully manage resource constraints.

## System Limits
- **Memory (RAM):** The App Service is strictly limited to 1 GB of RAM. Loading massive files into memory at once will cause an OOM (Out of Memory) crash.
- **Compute (CPU):** The F1 tier provides exactly 60 minutes of active CPU processing time per day. 
- **Troubleshooting:** Heavy tasks like a "Cold Start" or a rapid Docker retry loop can drain the daily CPU quota quickly. Once the container is warm, standard LLM chat queries consume less than 2 seconds of compute time each.