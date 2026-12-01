# VULN-01 : Injection SQL (recherche de tickets)

## Emplacement
`app/tickets.py`, fonction `search_tickets` (ligne 35), atteinte par `GET /tickets/?q=...`.

```python
f"WHERE {scope} AND title ILIKE '%{term}%' ORDER BY id"
```

## Cause
La saisie `term` est concaténée dans le texte SQL. Une apostrophe ferme la chaîne et la suite
est interprétée comme du code. Le filtre de rôle (`scope`) est dans la même requête : il peut
donc être neutralisé.

## Impact
- Lecture des tickets de tous les clients.
- Lecture d'autres tables (`users`, y compris les empreintes de mots de passe).
- Le pilote acceptant plusieurs instructions séparées par `;`, **modification ou suppression**
  de données avec les droits du compte `helpdesk`, propriétaire des tables.
- Le script Docker crée ce compte sans droits superutilisateur, ce qui limite la portée. Ne lancez
  jamais le laboratoire avec le compte `postgres`.

## Démonstration (locale)
Connecté en tant que `alice`, saisir dans la barre de recherche :

1. `'` : erreur 500 (la syntaxe SQL est cassée).
2. `%' OR 1=1 --` : le ticket confidentiel de `bob` apparaît.
3. `zzz%' UNION SELECT id, username || ':' || role, 'open', 'low', now() FROM users --` :
   la colonne « Title » liste les comptes et leurs rôles.

Restez sur ces requêtes en lecture. En cas de modification accidentelle : `flask --app wsgi reset-db`.

## Correction recommandée
Utiliser l'ORM, qui transmet la saisie comme paramètre. Remplacer **tout le corps** de
`search_tickets` par :

```python
    query = visible_tickets().where(Ticket.title.icontains(term, autoescape=True))
    return db.session.scalars(query).all()
```

`autoescape=True` traite aussi `%` et `_` comme des caractères ordinaires.
Défense complémentaire : compte de base de données au moindre privilège.

## Vérification
`pytest tests/vulnerabilities/test_vuln01_sql_injection.py` (voir [README](README.md#après-correction)).
