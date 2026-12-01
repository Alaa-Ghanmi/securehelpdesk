# VULN-04 : Mauvaise configuration de sécurité

## Emplacement
- `app/debug.py` : route `/debug/config` sans authentification.
- `app/__init__.py`, ligne 29 : cette route de diagnostic est toujours activée.
- `app/__init__.py`, ligne 52 : aucun en-tête de sécurité ajouté aux réponses.

## Cause
Un outil de diagnostic destiné au développement est resté actif et renvoie des secrets. Aucune
politique d'en-têtes HTTP n'a été définie.

## Impact
- Divulgation de `SECRET_KEY` : un attaquant peut **forger un cookie de session** et se faire
  passer pour un autre utilisateur, administrateur compris.
- Divulgation de l'URL de base de données avec son mot de passe.
- Divulgation des versions (aide à la reconnaissance).
- Sans en-têtes : pas de seconde barrière contre le XSS, affichage possible dans une iframe
  (clickjacking), interprétation de type MIME par le navigateur.

## Démonstration (locale)
Sans être connecté :

```bash
curl http://localhost:5000/debug/config
curl -I http://localhost:5000/login
```

La première commande affiche vos secrets **de laboratoire** ; la seconde ne montre ni
`Content-Security-Policy` ni `X-Frame-Options`. Ne publiez pas ces sorties telles quelles dans
un rapport : masquez les valeurs.

## Correction recommandée
1. Dans `app/__init__.py`, supprimer `app.register_blueprint(debug.bp)`, retirer `debug` de la
   ligne d'import, puis supprimer `app/debug.py`.
2. Au même endroit que le commentaire VULN-04, avant `return app` :

```python
    @app.after_request
    def security_headers(response):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; object-src 'none'; "
            "base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        return response
```

3. **Les secrets exposés sont compromis** : les remplacer (« révoquer d'abord »). Générer une
   nouvelle `SECRET_KEY` (`python -c "import secrets; print(secrets.token_hex(32))"`) et changer
   le mot de passe PostgreSQL, ou, dans ce laboratoire, supprimer `.env` et les volumes
   (`docker compose down -v`) puis relancer `python generate_env.py`.

## Vérification
`pytest tests/vulnerabilities/test_vuln04_misconfiguration.py`
