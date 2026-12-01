# VULN-03 : Cross-site scripting (XSS) stocké

## Emplacement
`app/templates/tickets/detail.html`, ligne 12 :

```jinja
{{ ticket.description|safe }}
```

## Cause
Jinja2 échappe le HTML par défaut. Le filtre `safe` désactive cette protection pour une donnée
saisie par l'utilisateur, enregistrée telle quelle puis renvoyée à chaque lecteur.

## Impact
Le script d'un client s'exécute dans le navigateur du technicien ou de l'administrateur qui
ouvre le ticket. Il peut agir en son nom (il peut lire le jeton CSRF dans la page et envoyer des
formulaires, par exemple créer un compte administrateur), modifier l'affichage ou lire le contenu
visible. Le cookie de session est `HttpOnly` : il n'est pas lisible par le script, ce qui
n'empêche pas ces actions.

## Démonstration (locale, inoffensive)
1. En tant que `alice`, créer un ticket avec la description :

   ```html
   <script>alert('XSS-LAB sur ' + document.domain)</script>
   ```

2. Se connecter en tant que `admin` (navigation privée) et ouvrir ce ticket.
3. La boîte d'alerte s'affiche : le script d'`alice` s'exécute chez l'administrateur.

N'utilisez aucune charge qui envoie des données vers l'extérieur.

## Correction recommandée
Supprimer le filtre :

```jinja
{{ ticket.description }}
```

Les retours à la ligne restent affichés grâce à la classe CSS `ticket-description`.
Défense en profondeur : une `Content-Security-Policy` (voir VULN-04). Si du HTML enrichi était
nécessaire, il faudrait un nettoyage par liste blanche avec une bibliothèque dédiée.

## Vérification
`pytest tests/vulnerabilities/test_vuln03_stored_xss.py`
