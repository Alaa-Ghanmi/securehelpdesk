# Pipeline CI et politique de blocage

## Les cinq contrôles du cahier des charges (4.3)

| Contrôle | Job | Outil | Le build échoue si | Justification |
|---|---|---|---|---|
| Analyse statique | `sast` | Semgrep | un résultat de sévérité `ERROR` | Défaut probablement exploitable dans notre code |
| Dépendances | `dependencies` | pip-audit | une vulnérabilité connue, quelle que soit sa gravité | pip-audit ne filtre pas par gravité ; nos dépendances sont peu nombreuses, les mettre à jour coûte peu |
| Image | `image-scan` | Trivy | une CVE critique ayant un correctif, ou un secret détecté | Évite un blocage permanent sur des CVE système sans correctif |
| Secrets | `secrets` | Gitleaks (`--redact`) | tout secret dans l'historique analysé | Un secret exposé est considéré comme compromis |
| Déploiement | `iac` | Trivy config | une erreur haute ou critique | Empêche un déploiement non durci |

Le job `tests` bloque aussi : une correction ne doit pas casser l'application.
Aucun job n'utilise `allow_failure`.

## Exceptions et échéances

| Cas | Condition | Échéance maximale | Mise en œuvre |
|---|---|---|---|
| Dépendance sans correctif | justification écrite, accord d'un second membre | 7 jours | `pip-audit --ignore-vuln <ID>` |
| Vulnérabilité non atteignable dans notre code | preuve écrite, accord d'un second membre | 14 jours | idem |
| Faux positif SAST | commentaire expliquant la raison | revue à chaque version | `# nosemgrep: <id-de-regle>` |
| Exception image ou déploiement | justification, date d'expiration | 14 jours | `.trivyignore.yaml` avec `expired_at` |
| Secret réel | aucune exception | rotation immédiate | révoquer, puis purger |

### Registre des exceptions

| ID | Raison | Validée par | Expire le |
|---|---|---|---|
| (aucune) | | | |

## Versions des outils

Les images des scanners ont une version fixée, jamais `latest`. Trivy est fixé à `0.69.3` :
des versions ultérieures publiées en mars 2026 ont été compromises
(<https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23>).
Amélioration possible : fixer chaque image par son empreinte (digest).

## Limites

- Semgrep ne détecte pas l'IDOR (VULN-02) : les tests et la revue manuelle le couvrent.
- Nos trois règles locales ciblent des motifs connus ; elles ne prouvent pas l'absence d'autres failles.
- Un pipeline vert signifie seulement qu'aucun résultat ne dépasse ces seuils.
