# Rapport d'analyse — efficacité de brassage (1000 simulations)

Date d'exécution: 2026-12-15  
Source des résultats: `xlsx/mixing_efficiency_out.xlsx`

## 1) Objectif

Vérifier l'hypothèse suivante: **l'algorithme brasse-t-il efficacement les participant·es sur une session de 4 matchs, avec 10 à 18 joueur·euses ?**

Tu avais l'impression de « ne voir qu'environ la moitié des participant·es ». Cette analyse quantifie précisément ce point.

---

## 2) Protocole utilisé

- **1000 sessions simulées**
- Taille de session aléatoire: **10 à 18** participant·es
- Rounds: **4**
- Préférences par round:
  - type: `balanced, balanced, level, level`
  - genre: `mixed, open, mixed, open`
- Optimisation:
  - seeds testés: **0 à 9**
  - `num_iter = 435`
- Seed global de reproductibilité: **42**
- Sessions valides: **1000/1000** (aucun échec)

---

## 3) Données calculées (métriques)

### 3.1 Mécaniques de base

Pour chaque joueur·euse, pour chaque session:

- `games_played`: nb de rounds joués
- `times_benched`: nb de rounds bench
- `play_rate`: part des rounds joués

### 3.2 Diversité des rencontres

- `unique_coparticipants`: nb de personnes rencontrées dans le même terrain (partenaire + adversaires)
- `unique_opponents`: nb d'adversaires distincts rencontrés

### 3.3 Couvertures normalisées (opportunités réalisables)

- `co_coverage`: couverture co-participant·es **normalisée par l'opportunité max atteignable**
- `opp_coverage`: idem pour les adversaires

Cette normalisation évite de pénaliser artificiellement un·e joueur·euse qui a moins joué (bench).

### 3.4 Indicateur composite principal

`composite_indicator = play_rate × (0.5 × co_coverage + 0.5 × opp_coverage)`

Interprétation:
- proche de 1.0: très bon brassage + bonne présence en jeu
- plus bas: brassage limité et/ou beaucoup de bench

### 3.5 Indicateur « ressenti » (brut, sans normalisation d'opportunité)

Pour répondre exactement à ton intuition:

- `raw_co_ratio = unique_coparticipants / (n_players - 1)`
- `raw_opp_ratio = unique_opponents / (n_players - 1)`

`raw_co_ratio` dit **quelle part réelle de la session** tu as effectivement croisée.

---

## 4) Résultats globaux

## 4.1 Agrégats session (1000 sessions)

- `mean_play_rate`: **0.8704**
- `mean_co_coverage`: **0.8265**
- `mean_opp_coverage`: **0.8429**
- `mean_composite_indicator`: **0.7230**

Distribution de `mean_composite_indicator` par session:
- p05: **0.5947**
- p25: **0.6778**
- médiane: **0.7340**
- p75: **0.7765**
- p95: **0.8229**

### Lecture

Globalement, le brassage est **bon** sur les opportunités réellement jouables (co/opponent coverage > 0.82 en moyenne), avec un composite moyen de 0.723.

---

## 4.2 Résultat clé sur ton ressenti « je ne vois que la moitié »

Sur l'indicateur brut `raw_co_ratio` (part réelle des participant·es vues):

- moyenne globale: **0.6511** (65.1%)
- médiane: **0.6429**
- p05: **0.4706**
- p95: **0.8333**

👉 Donc, **en moyenne**, on voit environ **65%** des autres participant·es (pas 50%).  
Mais dans les cas défavorables (petits percentiles), on peut descendre vers **47%**, ce qui explique le ressenti ponctuel.

---

## 4.3 Effet de la taille de session (important)

`raw_co_ratio` moyen par taille:

- 10 joueur·euses: **0.8054**
- 12 joueur·euses: **0.7822**
- 14 joueur·euses: **0.6494**
- 16 joueur·euses: **0.6254**
- 18 joueur·euses: **0.5321**

### Lecture

Plus la session est grande, plus la proportion brute de personnes vues baisse (logique avec seulement 4 rounds).  
À **18 joueur·euses**, on est très proche de « voir seulement la moitié » (53.2% en moyenne).

---

## 4.4 Résumé par genre (brut observé)

- Femmes:
  - `mean_composite_indicator`: **0.7234**
  - `mean_play_rate`: **0.8565**
  - `mean_bench_rate`: **0.1435**
- Hommes:
  - `mean_composite_indicator`: **0.7423**
  - `mean_play_rate`: **0.8991**
  - `mean_bench_rate`: **0.1009**

Note: une ligne `Gender = NaN` existe (1 personne sans genre exploitable dans les données source).

---

## 5) Conclusion

### Réponse courte

- **Oui**, l'algorithme brasse plutôt bien au sens « opportunités atteignables ».
- **Ton ressenti est néanmoins plausible**, surtout dans les grandes sessions (17–18), où la part brute de personnes réellement croisées tombe vers ~50–58%.

### Interprétation opérationnelle

Le facteur limitant principal n'est pas forcément un défaut de l'algo: c'est surtout la combinaison
- 4 rounds fixes
- taille de roster élevée
- contrainte de bench/équilibrage.

---

## 6) Recommandations pratiques

1. **Si priorité = rencontrer plus de monde**, augmenter le nombre de rounds (ex. 5–6) quand `n_players >= 16`.
2. Ajouter un mode optionnel « brassage max » (pondération plus forte sur nouvelles rencontres).
3. Afficher une estimation en UI avant génération: « couverture attendue ≈ X% » selon taille de session.
4. Suivre en continu `raw_co_ratio` dans les futures analyses (c'est le meilleur proxy du ressenti utilisateur).

---

## 7) Où retrouver les données

Le fichier de sortie contient:

- `Summary` (paramètres de run)
- `Session Metrics` (1 ligne par session)
- `Per Player Session` (1 ligne par joueur·euse et session)
- `Per Player` (agrégats joueur·euse)
- `Gender Summary`
- `By Session Size`

Fichier: `xlsx/mixing_efficiency_out.xlsx`
