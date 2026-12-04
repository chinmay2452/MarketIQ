# MarketIQ Dashboard — deployment component

This Streamlit dashboard presents selected analytics from CSV exports produced in SAS Viya.

## Included
- Sales overview with date and product-type filters
- Product performance analytics
- Supplier/purchase overview
- Existing SAS PROC GLMSELECT regression summary

## Data
The `data/` folder contains analytical extracts. Personal contact and street-address fields were excluded from the dashboard package. `NC_CUSTOMER` is not included because its relationship to sales has not been validated and its fields are personally identifying.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Render
1. Push this project to the MarketIQ GitHub repository.
2. In Render, create a new Blueprint or Web Service from that repository.
3. Use the settings in `render.yaml` (or set the build/start commands shown there).
4. For CI-gated deployment, set `autoDeploy: false`.
5. In Render, copy the service Deploy Hook URL.
6. Add it to GitHub repository Settings → Secrets and variables → Actions as `RENDER_DEPLOY_HOOK_URL`.
7. Add the deployment job from `.github/workflows/ci.yml` (see `deploy-job.yml.example`) after `validate-repository`.

## CI/CD behavior
The deployment job should run only on pushes to `main`, and only after the existing CI validation job passes. Pull requests run CI but do not deploy.

## Important scope
This deploys the Streamlit dashboard and its bundled CSV extracts. It does not deploy SAS Viya, execute SAS programs, or automatically synchronize data from SAS Viya. Re-export and update the CSVs when source data changes.

## Metric interpretation
The regression summary is copied from the existing SAS PROC GLMSELECT output. The dashboard does not retrain that model. The model output shows R²=0.0005 and overall p=0.5497, so it is not statistically significant at the 5% level.
