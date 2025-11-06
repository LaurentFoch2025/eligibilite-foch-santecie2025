# SANTECIE – Foch : Éligibilité des actes (Streamlit)

Application Streamlit pour consulter et filtrer les règles d'éligibilité des soins par service, avec upload d'Excel, recherche et export CSV.

## Fichiers
- `streamlit_app.py` — code de l'application
- `requirements.txt` — dépendances Python
- `santecie_eligibilite_norm.csv` — jeu de données par défaut (utilisé si aucun Excel n'est uploadé)
- `logo_foch.png`, `logo_santecie.jpg` — logos d'entête

## Déploiement sur Streamlit Cloud
1. Créez un dépôt GitHub (public ou privé) et ajoutez ces fichiers.
2. Rendez-vous sur https://share.streamlit.io → **New app**.
3. Sélectionnez votre dépôt, indiquez **Main file path**: `streamlit_app.py`.
4. **Deploy** — votre app est accessible via une URL du type `https://votre-app.streamlit.app`.

## Déploiement local (optionnel)
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```
