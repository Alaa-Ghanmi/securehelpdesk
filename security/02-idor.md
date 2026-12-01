# VULN-02 : Contrôle d'accès défaillant (IDOR)

## Emplacement
`app/tickets.py`, fonction `view_ticket` (ligne 81), route `GET /tickets/<id>`.

```python
ticket = db.get_or_404(Ticket, ticket_id)  # aucune vérification du propriétaire
```

## Cause
La route vérifie l'**authentification** (`@login_required`) mais pas l'**autorisation** : elle
ne contrôle pas que le ticket demandé appartient à l'utilisateur. La liste est filtrée, mais
masquer un lien ne protège pas l'objet. Les identifiants séquentiels se devinent facilement.

## Impact
Tout compte, y compris créé par auto-inscription, peut lire tous les tickets en énumérant les
identifiants : atteinte à la confidentialité.

## Démonstration (locale)
1. Se connecter en tant que `alice` : le ticket de `bob` n'est pas dans la liste.
2. Ouvrir `http://localhost:5000/tickets/3`.
3. La description privée (`FLAG-BOB-PRIVATE`) s'affiche.

La modification (`POST /tickets/3/update`) est, elle, correctement protégée.

## Correction recommandée
Dans `app/tickets.py`, ajouter cette fonction au-dessus de `view_ticket` :

```python
def can_view(ticket):
    if current_user.role == "admin":
        return True
    if current_user.role == "technician":
        return ticket.technician_id == current_user.id
    return ticket.client_id == current_user.id
```

puis, juste après le chargement du ticket :

```python
    if not can_view(ticket):
        abort(404)
```

Un `404` évite de confirmer l'existence du ticket. Des UUID ne remplaceraient pas ce contrôle.

## Vérification
`pytest tests/vulnerabilities/test_vuln02_idor.py`
