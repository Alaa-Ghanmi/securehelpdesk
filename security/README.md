# Laboratoire de sécurité

> **Application volontairement vulnérable.** Démonstrations uniquement contre votre propre
> instance locale (`localhost`), avec les données fictives fournies.

| ID | Faille | OWASP Top 10:2025 | Emplacement | Fiche |
|----|--------|-------------------|-------------|-------|
| VULN-01 | Injection SQL | A05 Injection | `app/tickets.py`, `search_tickets` (l. 35) | [01](01-sql-injection.md) |
| VULN-02 | Contrôle d'accès défaillant (IDOR) | A01 Broken Access Control | `app/tickets.py`, `view_ticket` (l. 81) | [02](02-idor.md) |
| VULN-03 | XSS stocké | A05 Injection | `app/templates/tickets/detail.html` (l. 12) | [03](03-stored-xss.md) |
| VULN-04 | Mauvaise configuration | A02 Security Misconfiguration | `app/debug.py`, `app/__init__.py` (l. 29 et 52) | [04](04-misconfiguration.md) |

Référence : <https://owasp.org/Top10/2025/>. Dans le code, cherchez `VULN-0`.
Les numéros de ligne correspondent à la version initiale.

## Avant de commencer

1. Lancez l'application (voir le README principal).
2. Repartez des données initiales : `flask --app wsgi reset-db`.
3. Comptes : `alice`, `bob` (clients), `tech1`, `tech2`, `admin`.
   Mot de passe : la valeur de `SEED_PASSWORD` dans votre fichier `.env`.

Sur une base fraîchement réinitialisée, les tickets 1 et 2 sont à `alice`, le ticket 3 à `bob`.

## Après correction

Chaque fichier `tests/vulnerabilities/test_vuln0X_*.py` contient des tests `test_vulnerable_*`
(la faille est présente) et un test `test_secure_*` marqué `xfail(strict=True)`.
Après une correction : les premiers échouent et le second devient « XPASS(strict) », signalé
comme échec. Retirez alors le marqueur `xfail` et supprimez les `test_vulnerable_*`.

## Limites : ce qui n'est PAS couvert

Ces quatre failles sont les failles **intentionnelles**. L'application n'est pas pour autant
sûre ailleurs ; aucun audit ni scanner de sécurité n'a été exécuté. Faiblesses connues :

- aucune limitation des tentatives de connexion (force brute possible) ;
- HTTP sans TLS, cookie de session sans attribut `Secure` ;
- politique de mot de passe minimale, pas de MFA ;
- l'inscription révèle si un nom d'utilisateur existe ;
- pas de journalisation de sécurité ni d'alertes ;
- pas de migrations de base de données ;
- dépendances et image de base non analysées (versions directes fixées, pas de fichier de verrouillage avec empreintes).
