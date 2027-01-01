# What the suite defends against

> Triage du 26 décembre 2026 : les noms datés de certains fichiers retiennent leur origine
> d’audit, pas un statut d’archive. Chaque test source restant protège un comportement actif
> ou une régression de sécurité encore pertinente et a été conservé. Les rapports d’audit et
> journaux chronologiques, eux, ne sont plus dans l’arbre actif ; voir [AUDITS.md](AUDITS.md).

This page lists the situations the project treats as **adversarial**: the ones where the obvious
path fails, and, for each, the test that fixes it. It is not a map of the suite (941 tests:
916 passed and 25 skipped on Windows; 932 passed and 9 skipped under Linux); it is the short list
of cases someone decided were worth a test, plus what is deliberately not covered.

A case that is not written down is a case nobody tested. The list itself was the second half of
issue #94 (the external review's item 16).

## The secret pipe

The parent writes the secrets as JSON on the child's standard input; `__main__` reads it before
importing the engine. Every test below lives in `tests/test_secrets_tube.py`, unless named
otherwise.

| Case | Test |
|---|---|
| Two of the eight keys arrive by the pipe, not in the environment the parent builds for the child | `test_les_secrets_arrivent_par_le_tube_pas_par_l_environnement` |
| Once the engine module is loaded, the secrets leave the child's environment for `SECRETS_RECUS` | `test_le_moteur_reprend_les_secrets_hors_environnement` |
| The module still sees them while it is imported, and the live environment loses them after | `test_les_secrets_sont_presents_pendant_l_import_et_absents_apres` |
| The eight keys of the realistic payload are all set, far below the cap | `test_la_charge_reelle_des_huit_secrets_tient_sous_le_plafond` |
| A key outside the eight is ignored - a pipe cannot rewrite `CONFIG_FILE` | `test_le_point_d_entree_n_accepte_que_les_huit_cles` |
| Invalid JSON sets nothing (the test checks one key; the code returns before assigning any) | `test_le_point_d_entree_ignore_un_json_invalide` |
| A terminal is not read (reading it would block) | `test_le_point_d_entree_ignore_un_terminal`, `test_un_descripteur_zero_terminal_n_est_pas_lu` |
| A `--windowed` binary has no `sys.stdin`; the pipe is descriptor 0 | `test_le_binaire_fenetre_lit_le_descripteur_zero_quand_stdin_est_none` |
| Exactly 64 KiB is accepted whole | `test_une_charge_de_exactement_64_kio_est_acceptee` |
| 64 KiB plus one byte is dropped whole | `test_un_octet_de_plus_que_64_kio_perd_le_lot`, `test_un_tube_de_plus_de_64_kio_perd_tout_plutot_que_la_moitie` |
| A value longer than the bound drops the whole batch | `test_une_valeur_trop_longue_perd_le_lot_entier` |
| A value at the bound is accepted, on the longest key name | `test_une_valeur_a_la_borne_est_acceptee` |
| A value carrying a NUL byte drops the whole batch | `test_une_valeur_avec_octet_nul_perd_le_lot_entier` |
| A value that cannot be encoded drops the whole batch | `test_une_valeur_incodable_perd_le_lot_entier` |
| Astral characters count as two units, as Windows counts them | `test_une_valeur_hors_bmp_compte_double` |
| `--verifier-tube` answers 0 or 3, and prints nothing | `test_le_mode_verification_du_tube_rend_un_code` |

## The secret at rest

| Case | Test |
|---|---|
| A tampered encrypted secret is refused | `tests/test_core.py::test_secret_altere_est_refuse` |
| An unreadable secret blob gives an empty store instead of raising | `tests/test_core.py::test_un_secret_illisible_donne_un_dictionnaire_vide` |
| The password never appears in clear **under DPAPI (Windows)** | `tests/test_core.py::test_le_mot_de_passe_n_apparait_pas_en_clair` |
| Without a keyring, the secret stays in the file **in clear** - the Linux fallback, deliberately unfixed: issue #92 | `tests/test_core.py::test_sans_trousseau_le_secret_reste_dans_le_fichier` |
| A keyring that does not answer gives a readable error | `tests/test_trousseau.py::test_un_trousseau_qui_ne_repond_pas_rend_une_erreur_lisible` |
| A clear that fails while leaving the secret behind is signalled | `tests/test_trousseau.py::test_un_clear_en_echec_qui_laisse_le_secret_est_signale` |
| The secret is written under the lock | `tests/test_trousseau.py::test_le_secret_est_chiffre_dans_le_verrou` |

## The configuration

| Case | Test |
|---|---|
| A field outside its range is refused, and the faulty ones are named | `tests/test_config.py::test_validation_signale_les_champs_fautifs`, `test_validation_refuse_une_fenetre_trop_large` |
| An e-mail address carrying a NUL byte is refused where the field is named, not later in `Popen` | `tests/test_config.py::test_une_adresse_avec_un_octet_nul_est_refusee` |
| A key whose shape is wrong is refused (NVD UUID, GitHub token, Ransomware.live) | `tests/test_config.py::test_une_cle_nvd_qui_n_est_pas_un_uuid_est_refusee`, `test_un_jeton_github_qui_n_a_pas_la_forme_est_refuse`, `test_une_cle_ransomware_tronquee_est_refusee` |
| The default settings carry no secret (the schema, not a write) | `tests/test_config.py::test_aucun_secret_dans_les_reglages` |
| A configuration file that has become unreadable falls back to the defaults instead of raising | `tests/test_core.py::test_des_reglages_illisibles_redonnent_les_defauts` |
| A write leaves no temporary residue | `tests/test_config.py::test_ecriture_atomique_sans_residu` |
| A failed write leaves nothing behind | `tests/test_core.py::test_une_ecriture_ratee_ne_laisse_pas_de_provisoire` |
| A key left in clear by an older version is migrated, and a failed migration keeps it | `tests/test_app_smoke.py::test_les_cles_en_clair_de_config_json_migrent_au_demarrage`, `test_une_migration_ratee_laisse_la_cle_dans_config_json` |
| The settings window refuses an invalid configuration before launching a run | `tests/test_app_smoke.py::test_le_panneau_refuse_une_configuration_invalide_avant_de_lancer` |
| A perimeter file that is not an object, or is unreadable, is refused or ignored | `tests/test_perimetre.py::test_un_fichier_qui_n_est_pas_un_objet_est_refuse`, `tests/test_core.py::test_un_perimetre_illisible_donne_un_dictionnaire_vide` |

A deliberate exception, written here so nobody takes it for an oversight: the **engine API keys**
(`nvd_api_key`, `ransomware_api_key`, `github_token`, `vulncheck_api_key`, `abusech_auth_key`, `otx_api_key`) may be read for legacy migration; the active store is encrypted and new abuse.ch keys never go in `config.json`. Four former per-service abuse.ch names are migrated to the one shared key. Legacy entries are
not credentials the project owns, the file is user-only, a warning says so when they are saved,
and the startup migration moves them to the secret store when it can. `test_config.py`'s
"no secret in the settings" only proves the **defaults** carry none; the write path is measured by
`tests/test_core.py::test_une_cle_du_moteur_ne_disparait_pas_a_la_sauvegarde`.

## The lock and concurrent runs

| Case | Test |
|---|---|
| A second instance is refused | `tests/test_core.py::test_deuxieme_instance_refusee` |
| The lock is released after use | `tests/test_core.py::test_verrou_libere_apres_usage` |
| A second execution is refused while one runs | `tests/test_runner.py::test_execution_refusee_si_une_autre_tourne` |
| An abandoned lock does not block the next run | `tests/test_historique.py::test_un_verrou_abandonne_ne_bloque_pas` |
| Writing the history waits for the lock instead of losing the entry | `tests/test_historique.py::test_enregistrer_attend_que_le_verrou_se_libere` |
| An engine that cannot be launched is an error of the launch, not of the lock | `tests/test_runner.py::test_un_moteur_absent_n_est_pas_un_verrou_indisponible` |
| A lock whose `__enter__` raises is reported as an unavailable lock, not as a trace | `tests/test_runner.py::test_un_verrou_impossible_ne_remonte_pas` |
| A `Popen` that refuses its arguments (NUL byte) is a launch error too | `tests/test_runner.py::test_un_argument_invalide_pour_popen_est_un_moteur_non_lance` |

## The network and the preflight

| Case | Test |
|---|---|
| No network at all: the runner returns `reseau` and the report is postponed, not lost (the process exits 1, so the task retries) | `tests/test_runner.py::test_execution_reportee_sans_reseau` |
| The preflight writes its verdict and its duration, in both outcomes | `tests/test_runner.py::test_le_prevol_journalise_son_verdict_et_sa_duree`, `tests/test_runner.py::test_execution_reportee_sans_reseau` |
| One witness answering is enough | `tests/test_runner.py::test_reseau_disponible_des_qu_une_source_repond` |
| Every witness failing means no network | `tests/test_runner.py::test_reseau_indisponible_quand_tout_echoue` |

## The alert channels

| Case | Test |
|---|---|
| An http webhook refused at the dialog writes nothing | `tests/test_app_smoke.py::test_un_webhook_http_refuse_n_ecrit_rien` |
| An http webhook in the settings is signalled | `tests/test_webhook_http.py::test_un_webhook_http_actif_est_signale` |
| An address without https, an improbable Telegram token, an empty chat id are refused | `tests/test_canaux.py::test_une_adresse_sans_https_est_refusee`, `test_un_jeton_telegram_improbable_est_refuse`, `test_un_identifiant_de_conversation_vide_est_refuse` |

## The state files

| Case | Test |
|---|---|
| A corrupted history file does not raise | `tests/test_historique.py::test_un_fichier_abime_ne_leve_pas` |
| An unreadable history raises instead of being silently emptied | `tests/test_historique.py::test_un_fichier_illisible_leve_au_lieu_de_rendre_vide` |
| The history stays bounded | `tests/test_historique.py::test_l_historique_est_borne` |

## The pinned engine

| Case | Test |
|---|---|
| A different fingerprint is refused | `tests/test_engine_loader.py::test_une_empreinte_differente_est_refusee` |
| A tampered engine is not executed | `tests/test_engine_compat.py::test_un_moteur_trafique_n_est_pas_execute`, `tests/test_engine_compat.py::test_un_moteur_modifie_est_refuse` |
| A run refuses a non-conforming engine | `tests/test_engine_compat.py::test_une_execution_refuse_un_moteur_non_conforme` |
| A pre-imported `veille` cannot shadow the pinned one in the frozen binary | `tests/test_engine_loader.py::test_un_veille_deja_importe_est_refuse_en_fige` |
| The vendored bytes carry the contracts 1.8.43 depends on (`SECRETS_RECUS`, no redirect, the day marker, `CorpsLu`) | `tests/test_engine_compat.py::test_la_copie_vendorisee_porte_les_contrats_de_1_8_43` |
| The vendored engine carries optional CVEListV5 enrichment, default off, filling only CVE corroborated by two distinct sources without touching scores | `tests/test_engine_compat.py::test_la_copie_vendorisee_porte_l_enrichissement_cvelistv5_optionnel`, `tests/test_engine_compat.py::test_la_copie_vendorisee_n_enrichit_que_les_cve_corroborees_par_deux_sources` |
| The pinned engine actually enables the finite e-mail size cap | `tests/test_audit_2026_12_17.py::test_le_moteur_vendorise_active_le_plafond_email_par_defaut` |

## The daily PDF

| Case | Test |
|---|---|
| A glyph absent from DejaVuSans never becomes an empty square in the PDF | `tests/test_pdf_rapport.py::test_le_texte_du_pdf_remplace_les_emojis_et_drapeaux` |
| Raw Markdown heading markers become styled headings | `tests/test_pdf_rapport.py::test_les_marqueurs_de_titres_deviennent_des_styles` |
| URLs become links without swallowing their punctuation or accepting markup injection | `tests/test_pdf_rapport.py::test_les_url_deviennent_des_liens_sans_avaler_la_ponctuation` |
| An oversized URL is split only at measured, clickable fragments | `tests/test_pdf_rapport.py::test_une_url_trop_longue_est_coupee_en_ancres_qui_tiennent` |
| A bullet and its continuation stay in one block, including across a blank line inside a CVE description | `tests/test_pdf_rapport.py::test_les_lignes_d_un_element_restent_dans_le_meme_bloc`, `tests/test_pdf_rapport.py::test_une_ligne_vide_dans_une_cve_ne_coupe_pas_son_element` |
| The PDF carries real link annotations and section bookmarks | `tests/test_pdf_rapport.py::test_le_pdf_produit_des_liens_et_des_signets` |
| Every page carries its page number | `tests/test_pdf_rapport.py::test_le_pdf_numerote_ses_pages` |
| In PDF mode the e-mail carries the PDF alone, not a second text/HTML copy of the report | `tests/test_pdf_rapport.py::test_en_mode_pdf_le_rapport_n_est_pas_aussi_dans_le_texte_du_courriel` |
| A failed PDF build still sends the original text/HTML message without attachment | `tests/test_pdf_rapport.py::test_un_echec_du_pdf_laisse_partir_le_message_texte` |
| The PDF opens on a compact overview read from the engine header, with its top priorities | `tests/test_synthese_editions.py::test_le_pdf_ouvre_sur_une_synthese_compacte` |

## Multi-format e-mail (Text, HTML, PDF, JPG)

| Case | Test |
|---|---|
| All four formats coexist in one message: two alternative bodies, PDF and numbered JPG attachments | `tests/test_formats_rapport.py::test_les_quatre_formats_coexistent_dans_un_meme_courriel` |
| HTML alone is the clickable rich body, with no plain-text alternative; Text alone is plain only | `tests/test_formats_rapport.py::test_html_seul_garde_le_corps_riche_cliquable_sans_alternative_texte`, `tests/test_formats_rapport.py::test_texte_seul_ne_garde_pas_le_html_et_le_pdf_seul_reste_exclusif` |
| JPG alone automatically adds the clickable HTML body because JPEG carries no links | `tests/test_formats_rapport.py::test_jpg_seul_ajoute_le_html_cliquable_car_une_image_n_a_pas_de_liens` |
| PDF or JPG failure leaves the other selected format(s) intact; PDF alone falls back to original text/HTML | `tests/test_formats_rapport.py::test_un_echec_de_piece_jointe_n_empeche_pas_les_autres_formats`, `tests/test_formats_rapport.py::test_le_pdf_seul_en_echec_restaure_le_message_texte_html_d_origine` |
| The message installer is idempotent | `tests/test_formats_rapport.py::test_installer_est_idempotent_et_suit_les_formats_choisis` |
| JPG pages are valid full-size RGB JPEGs with the report hierarchy; oversize/too-many-page images are refused | `tests/test_jpg_rapport.py::test_le_jpg_produit_des_images_valides_avec_la_hierarchie_du_pdf`, `tests/test_jpg_rapport.py::test_les_garde_fous_de_taille_et_de_pages_empechent_une_piece_geante` |
| JPG page 1 keeps the AT A GLANCE frame with leading diagnostics and has no red accent bars under the title | `tests/test_jpg_rapport.py::test_la_page_1_garde_le_cadre_synthese_et_ne_met_plus_de_barres_rouges` |
| Settings accept all four formats, multiple choices, and still read legacy `texte`/`pdf` values | `tests/test_config.py::test_le_format_du_rapport_accepte_les_quatre_formats`, `tests/test_config.py::test_plusieurs_formats_se_cochent_et_les_anciens_reglages_restent_lisibles` |
| Four checkboxes are shown; unchecking Texte while ticking HTML/PDF/JPG saves the three formats | `tests/test_app_smoke.py::test_la_planification_coche_plusieurs_formats_de_rapport` |
| A list of formats crosses the engine environment without the legacy text ambiguity | `tests/test_runner.py::test_plusieurs_formats_sont_transmis_dans_l_ordre_au_moteur`, `tests/test_runner.py::test_le_texte_seul_reste_distinct_de_l_ancien_texte_plus_html` |

## Stack keyword suggestions

| Case | Test |
|---|---|
| Seven engine defaults are still proposed word for word; aliases, accents, prefixes and ambiguous prefixes behave as documented | `tests/test_suggestions_stack.py::test_les_produits_livres_par_le_moteur_restent_la_reference`, `tests/test_suggestions_stack.py::test_noms_reels_alias_casse_et_accents`, `tests/test_suggestions_stack.py::test_un_prefixe_non_ambigu_propose_deja_la_liste` |
| The 14 vetted listed companies and 21 retained keywords are suggested; the 222 experimental candidates are not injected | `tests/test_suggestions_stack.py::test_la_couche_societes_cotee_est_disponible_pour_la_saisie`, `tests/test_suggestions_pilote.py::test_seuls_les_mots_cles_de_securite_touches_sont_promus_dans_le_catalogue` |
| 54 evidence-backed 2026 terms, 16 strong external terms and 29 retained 2025 terms form the research layer; generic/rejected noise stays out | `tests/test_suggestions_stack.py::test_les_listes_de_recherche_retenues_sont_dans_le_catalogue_sans_bruit`, `tests/test_suggestions_stack.py::test_les_produits_des_recoltes_2025_2026_sont_proposes_avec_leurs_variantes` |
| Already-entered words are not proposed again; a hyphenated spelling stays distinct; unknown distinctive names only yield their normalized form | `tests/test_suggestions_stack.py::test_les_mots_deja_saisis_sont_exclus_sans_modifier_la_graphie_proposee`, `tests/test_suggestions_stack.py::test_les_variantes_avec_et_sans_tiret_restent_distinctes`, `tests/test_suggestions_stack.py::test_un_nom_inconnu_ne_propose_que_sa_forme_normalisee` |
| Suggestion buttons append to the keywords field without saving or replacing custom input, then vanish when already present | `tests/test_app_smoke.py::test_les_suggestions_de_stack_sont_cliquables_sans_remplacer_la_saisie`, `tests/test_app_smoke.py::test_une_suggestion_inconnue_normalisee_est_ajoutee_au_champ` |
| An ambiguous prefix returns sorted product-name candidates without choosing; an exact name, discriminating prefix or short text returns none | `tests/test_suggestions_stack.py::test_un_prefixe_ambigu_renvoie_des_noms_candidats_sans_choisir` |
| `IBM` offers five clickable product names; choosing IBM Power fills the name, leaves keywords untouched and then shows that product’s keywords | `tests/test_app_smoke.py::test_un_prefixe_ambigu_affiche_des_noms_de_produits_cliquables` |
| Apple gives eight product families, Google three, iOS resolves directly to Apple `ios`/`apple ios` and Android to `android`, with no Cisco IOS confusion | `tests/test_suggestions_stack.py::test_les_ecosystemes_apple_google_ios_android_sont_reconnus` |
| All nine languages carry the suggestion heading | `tests/test_i18n.py::test_toutes_les_langues_ont_les_memes_cles` |

## Editions, compact overview and local preview

| Case | Test |
|---|---|
| The compact overview reads the real header counts and only the first three priorities | `tests/test_synthese_editions.py::test_la_synthese_lit_les_chiffres_et_les_trois_priorites` |
| A missing or truncated header yields no overview, never guessed zeroes | `tests/test_synthese_editions.py::test_une_synthese_absente_ou_tronquee_ne_produit_rien` |
| Overview titles and labels are escaped and a non-http priority link is dropped | `tests/test_synthese_editions.py::test_le_bandeau_html_echappe_tout_et_ne_garde_que_les_liens_http`, `test_un_lien_de_priorite_non_http_est_oublie` |
| The local preview is decorated atomically and keeps its explicit not-sent banner | `tests/test_synthese_editions.py::test_le_decorateur_de_fichier_ecrit_l_apercu_local_atomiquement`, `test_l_apercu_lu_par_le_moteur_est_decore_et_n_envoie_rien` |
| Preview ignores delivery fields but still refuses an unknown timezone | `tests/test_synthese_editions.py::test_la_validation_d_apercu_ignore_les_champs_de_livraison` |
| The command produces a preview with an empty sender address and no password | `tests/test_synthese_editions.py::test_la_ligne_de_commande_genere_un_apercu_sans_adresse_configuree` |
| Invalid, unknown or path-like edition names, bad fields and bad perimeters are refused | `tests/test_synthese_editions.py::test_un_profil_invalide_est_refuse_avant_toute_execution`, `test_un_profil_inconnu_est_nomme` |
| A profile overrides recipient, window, format and title without mutating the base settings | `tests/test_synthese_editions.py::test_un_profil_change_destinataire_fenetre_format_et_titre_sans_muter_la_base` |
| Its own perimeter is written in its state directory, not over the global file | `tests/test_synthese_editions.py::test_un_profil_fournit_son_perimetre_sans_toucher_au_fichier_global` |
| The engine subject prefix keeps the original subject and is not duplicated | `tests/test_synthese_editions.py::test_greffer_ajoute_le_libelle_au_sujet_et_reste_idempotent` |
| An edition run uses its own working state, with explicit perimeter, preview path and label in the child environment only | `tests/test_synthese_editions.py::test_l_environnement_recoit_le_perimetre_l_apercu_et_le_libelle_explicites`, `test_le_lanceur_travaille_dans_l_etat_propre_a_l_edition` |
| The CLI accepts an edition only for report/preview and forwards the effective settings | `tests/test_synthese_editions.py::test_executer_applique_le_profil_et_transmet_son_etat_isole`, `test_une_edition_n_est_pas_acceptee_pour_les_alertes_ou_l_interface` |
| Local erasure removes edition profiles, states and named previews | `tests/test_app_smoke.py::test_effacer_donnees_retire_les_profils_et_etats_d_edition` |

## The published archives

Since 1.8.31 the release workflow opens **all four** archives before publishing
(`.github/workflows/release.yml`, jobs `windows` and `linux`): it requires exactly two archives per
platform, extracts each one, writes a known payload on the binary's standard input -
`--verifier-tube` must answer 0 for the full payload and 3 for a partial one - then runs the
archive's own `--doctor --json` on an empty data directory and hands the report to
`tools/verifier_archive.py`. That tool requires `Moteur` **and** `Moteur importable` to be `ok` -
an archive whose engine verifies but does not import passes the first line and fails the second,
the defect 1.8.30 shipped - and requires an archive named portable to report a portable data
directory. A missing archive, a binary that lost its pipe reading, an engine that does not import,
or a portable archive that does not start in portable mode therefore fails the build rather than
the download.

## The dated archive and the trends view

| Case | Test |
|---|---|
| Seven dates are kept; the older date JSON, HTML and TXT are removed | `tests/test_archive_tendances.py::test_la_retention_ne_garde_que_les_sept_dates_les_plus_recentes` |
| An index entry cannot carry a path, a non-date or a malformed value | `tests/test_archive_tendances.py::test_un_index_abime_ne_produit_pas_de_chemin_hors_archive` |
| A corrupt dated JSON or an empty HTML string is ignored | `tests/test_archive_tendances.py::test_un_json_abime_et_une_page_vide_sont_ignores` |
| HTML pages and text are rebuilt from the JSON without the engine | `tests/test_archive_tendances.py::test_reconstruire_refait_les_pages_depuis_le_json_sans_relancer_le_moteur` |
| The home page has a date picker checked against the date list and a no-JS date list | `tests/test_archive_tendances.py::test_la_page_accueil_offre_le_selecteur_valide_et_la_liste_sans_js` |
| A successful run archives the sent report; a failed one does not | `tests/test_archive_tendances.py::test_un_run_reussi_archive_le_rapport_envoye`, `test_un_run_en_echec_n_archive_pas` |
| The trend series covers the seven full days before today; an empty day stays at 0 | `tests/test_archive_tendances.py::test_la_serie_couvre_les_sept_jours_complets_avant_aujourd_hui` |
| Without a stats base or history the view returns None instead of raising | `tests/test_archive_tendances.py::test_tendances_sans_base_ou_sans_donnees_ne_levent_pas` |
| The panel exposes the Archive and Trends buttons; both no-op cleanly without data | `tests/test_app_smoke.py::test_le_panneau_offre_l_archive_et_les_tendances`, `test_ouvrir_archive_et_tendances_sans_donnees_ne_leve_pas` |

## Agent guardrails

The same checks live in the engine's `tests/test_garde_fous.py`.

| Case | Test |
|---|---|
| A secret path is refused by the denylist; an ordinary document is allowed | `test_la_denylist_refuse_un_secret_et_accepte_un_chemin_ordinaire` |
| Editing the policy itself is allowed but flagged for human review | `test_la_denylist_refuse_un_secret_et_accepte_un_chemin_ordinaire` |
| More changed files than the measured ceiling, or a duplicate path, is counted honestly | `test_un_changement_trop_large_est_mis_en_escalade`, `test_les_doublons_ne_gonflent_pas_le_compteur` |
| Automatic merge is refused even for a benign document | `test_l_auto_fusion_est_refusee_meme_pour_un_document` |
| A simple glob does not cross a directory, while `**` does | `test_un_motif_simple_ne_traverse_pas_les_dossiers` |
| Invisible direction, zero-width characters, variation selectors, newlines and Markdown links are made inert | `test_le_texte_non_fiable_est_inerte_et_marque` |
| Backticks in the untrusted text cannot close its code span; the output is bounded | `test_les_backticks_du_texte_ne_ferment_pas_le_code_span`, `test_le_texte_est_borne_et_le_cli_rend_les_codes_attendus` |

## Adversarial parsers (roadmap phase 1)

The offline fixtures live in the **engine repository's**
`tests/test_parseurs_adverses_phase1.py`; the application pins the same vendored bytes and its
compatibility test covers the new contracts. They do not replace the parsers: they pin what
the existing XML, compressed-response and JSON boundaries already refuse.

| Case | Test |
|---|---|
| External DOCTYPE and entity make no file or network request | `test_un_doctype_externe_ne_lit_ni_n_ouvre_de_connexion` |
| Nested entities hit the parser's amplification limit instead of expanding | `test_des_entites_imbriquees_ne_debordent_pas_le_parseur` |
| Huge numeric character reference is a source error, with no retry | `test_une_reference_numerique_enorme_est_une_erreur_de_source_sans_repli` |
| Truncated XML is reported as malformed | `test_un_xml_tronque_est_signale_par_le_parseur` |
| An oversized gzip response is stopped after bounded decompressed reads | `test_un_gzip_surdimensionne_est_refuse_au_dela_du_plafond_decompresse` |
| Oversized brotli/zstd responses follow the same cap when the optional codec is installed | `test_un_codec_compresse_optionnel_surdimensionne_reste_borne` (skipped without codec) |
| Deep JSON is refused at the collector boundary instead of escaping the run | `test_un_json_profond_est_refuse_par_le_decodeur_sans_echapper_au_run` |

## Phase 2: durable state, delivery results and local SBOM import

The engine tests live in `tests/test_phase2_engine.py` and
`tests/test_nukib_observation.py`; the application tests in `tests/test_evenements.py`,
`tests/test_sbom.py` and `tests/test_proprietes_phase2.py`.

| Case | Test |
|---|---|
| A v0 database is backed up, migrated to v2 and keeps its rows; a new database starts at v2 | `test_open_db_migre_une_ancienne_base_et_sauvegarde_avant`, `test_open_db_cree_une_base_neuve_deja_a_la_version_courante` |
| Each migration step is its own transaction; a later failure keeps earlier steps | `test_la_migration_est_une_transaction_par_palier` |
| A database newer than the engine is refused with a readable log, not silently used | `test_une_base_plus_recente_est_refusee_avec_un_mot_lisible` |
| Sources are counted as attempted only when really tried; disabled/unconfigured are named separately | `test_les_outcomes_distinguent_desactivee_et_non_configuree`, `test_le_rapport_montre_la_sante_par_source_et_les_non_tentatives` |
| `Retry-After` is honoured but capped, with jitter, and 429 is readable in health | `test_la_session_honore_un_retry_after_borne_et_gigue`, `test_un_retry_error_http_429_reste_une_erreur_http_lisible` |
| The typed event adapter rejects wrong versions, unknown statuses and unhashable mutations | `test_une_autre_version_ou_un_statut_inconnu_sont_refuses`, `test_propriete_l_adaptateur_d_evenement_refuse_sans_lever_les_formes_abimees` |
| Runner history records the structured status and per-channel/attachment result, never a URL | `test_le_lanceur_consomme_l_evenement_et_l_historise_sans_secret`, `test_les_webhooks_ont_un_resultat_par_canal_sans_url` |
| A partial failure queues only the failed channel; a confirmed channel is not sent again | `test_une_livraison_partielle_ne_met_en_attente_que_le_canal_en_echec`, `test_la_relance_ne_sollicite_que_le_canal_du_message_en_attente` |
| An uncertain delivery is recorded but never replayed automatically | `test_un_timeout_apres_envoi_est_incertain_pas_un_echec`, `test_une_relance_incertaine_n_est_pas_rejouee_automatiquement` |
| CycloneDX import rejects missing editor/product/version with a reason, ignores an invalid CPE and never invents a value | `test_un_composant_complet_devient_un_actif_sans_inventer_de_valeur`, `test_les_composants_imbriques_sont_lus_et_les_champs_manquants_rejetes` |
| SBOM preview writes nothing until confirmation; duplicates and the 100-asset cap are enforced | `test_l_apercu_n_ecrit_rien_et_la_confirmation_ajoute_le_lot`, `test_le_plafond_de_l_inventaire_refuse_le_lot_sans_ecrire` |
| The release SBOM is deterministic, complete for the lock and includes the pinned engine | `test_le_sbom_de_release_est_deterministe_et_complet` |
| The automatic update check can be refused; the manual button remains the explicit action | `test_le_reglage_de_verification_automatique_est_visible_et_persiste`, `test_le_bouton_manuel_verifie_encore_quand_l_automatique_est_desactive` |
| NÚKIB stays disabled in observation and its offline fixture exercises the parser | `test_nukib_est_catalogue_en_observation_desactivee`, `test_la_fixture_hors_ligne_exerce_le_parseur_et_non_la_collecte` |

## Phase 3: shadow score and edition management

The engine cases are in `tests/test_phase3_engine.py`; the application model/scheduling
cases in `tests/test_phase3_editions.py`, the window and preview paths in
`tests/test_app_smoke.py`, and the Trends exposure in `tests/test_archive_tendances.py`.

| Case | Test |
|---|---|
| Text signals reproduce a fixed expected decomposition (including negations and empty input), not a tautological sum | `test_signaux_du_texte_conservent_exactement_le_score_reel` |
| Exploitation reported by text, KEV, SSVC and a public module counts once; the real score/severity/tags stay unchanged | `test_une_exploitation_confirmee_ne_vaut_qu_un_niveau`, `test_un_module_metasploit_reste_un_poc_dans_le_score_fantome` |
| KEV/VulnCheck/EUVD are removed from independent corroboration without changing `corroborated_forts` or the real score | `test_la_corroboration_independante_exclut_les_registres_d_exploitation` |
| A non-empty `preselect` and `choose_alerts` are identical before and after applying the shadow score | `test_appliquer_le_score_fantome_ne_change_pas_le_reel_ni_les_alertes` |
| A v2 database is backed up and migrated to v3 with its rows; the new table exists | `test_migration_v2_vers_v3_cree_la_table_et_sauvegarde` |
| Shadow scores are upserted/purged, and a missing shadow table cannot leave real statistics half-written | `test_store_stats_ecrit_et_met_a_jour_le_score_fantome`, `test_une_table_fantome_absente_ne_laisse_pas_les_stats_reelles_a_moitie` |
| Ranking comparison reports overlap, tau-b (undefined excluded), threshold crossings and category averages, filtered by version | `test_comparer_scores_fantomes_mesure_rangs_et_franchissements` |
| Edition profiles round-trip with a schedule; invalid planifications are refused without writing and planification alone is rejected | `test_enregistrer_et_recharger_un_profil_avec_planification`, `test_une_planification_invalide_est_refusee_sans_ecrire`, `test_la_planification_seule_est_refusee` |
| A bad edit does not overwrite the valid profile file; task names are prefixed and validated | `test_une_ecriture_invalide_ne_remplace_pas_le_fichier_valide`, `test_le_nom_de_tache_est_prefixe_et_controle` |
| Scheduling installs only profiles with an hour, removes a decoched profile, and migration checks edition tasks too | `test_programmer_editions_installe_et_retire_seulement_les_taches_concernees`, `test_migrer_taches_verifie_aussi_les_editions_planifiees` |
| Task enumeration finds timers/services or Windows task names under the edition prefix, rejects an invalid prefix, and still removes a known profile task when enumeration fails | `test_lister_linux_retrouve_timers_et_services_du_prefixe`, `test_lister_windows_ne_garde_que_les_noms_valides_du_prefixe`, `test_lister_refuse_un_prefixe_qui_n_est_pas_un_nom_de_tache`, `test_une_enumeration_en_echec_garde_le_retrait_direct_du_profil_connu` |
| Deleting all data removes edition tasks from the prefix even when the profile file is unreadable (no orphan keeps firing) | `test_effacer_donnees_retire_les_taches_d_edition_orphelines` |
| Every translation keeps the exact format specs of English, so a preformatted `tau` cannot crash seven locales | `test_les_specifications_de_format_suivent_l_anglais` |
| ZIP and tar.gz archives stay byte-identical after mtimes or creation order change, with fixed timestamps/owners and normalised modes | `test_zip_deterministe_ignore_les_mtimes_et_l_ordre_de_creation`, `test_tar_gz_deterministe_avec_proprietaires_et_dates_fixes` |
| A tar keeps PyInstaller's internal relative symlinks and refuses a target outside the tree; ZIP refuses links; a Windows junction is found before descending and a hardlink trap on the old predictable temp name does not receive the archive | `test_tar_conserve_les_liens_symboliques_internes_et_refuse_l_exterieur`, `test_une_jonction_windows_est_refusee_avant_de_descendre`, `test_un_temporaire_previsible_ne_detourne_pas_l_ecriture` |
| The comparer confirms byte and member identity, names a changed member, and returns 0 only for identical archives; initial epoch handling is bounded and rejects invalid input | `test_comparer_distingue_un_membre_change_et_confirme_l_identite`, `test_la_commande_comparer_rend_zero_pour_identique_et_un_pour_different`, `test_epoch_source_lit_l_environnement_et_refuse_une_valeur_fausse` |
| The comparer keeps duplicate ZIP member names in its counts and still reports the differing name | `test_le_comparateur_ne_perd_pas_les_noms_dupliques` |
| Both build scripts use the normalised helper and the pinned epoch, and the archive fingerprint includes the global hash and each member | `test_les_deux_scripts_de_construction_emploient_le_helper_normalise`, `test_empreinte_archive_rend_le_hash_global_et_les_membres` |
| The Editions window lists profiles; an edition preview passes its own state, perimeter, formats and recipient and opens its HTML file | `test_la_fenetre_des_editions_liste_les_profils`, `test_lancer_un_apercu_d_edition_transmet_ses_options_et_ouvre_son_fichier` |
| The Trends view exposes the shadow comparison computed from schema v3 rows | `test_la_vue_tendances_expose_la_comparaison_du_score_fantome` |

## Alert sharing

The engine's sharing suite is `tests/test_partage_alertes.py`, with the daily share tests
updated in `tests/test_partage_2026_12_19.py` and the scoped remote-image assertion in
`tests/test_amelioration_360_phase1.py`.

| Case | Test |
|---|---|
| Daily, ordinary alert and AI/Orca alert HTML emails carry the same `Partager sur` markup with X, Bluesky and Telegram logos and Discord as a text link (no Discord image); the link opens the web client without pretending to pre-fill a message; their plain-text alternatives carry the same URLs in plain text; the text spacing after the signature matches | `test_le_mail_html_porte_partager_sur_avec_trois_logos_et_discord_en_texte`, `test_le_mail_d_alerte_reprend_le_meme_pied_logo_que_le_rapport`, `test_l_alerte_orca_a_le_meme_pied_dans_ses_deux_formats`, `test_le_logo_discord_ouvre_le_client_web_sans_pretendre_a_un_intent` |
| Chat alert posts keep their prior bounded text and get no share footer, so Discord/Telegram cannot truncate a share link | `test_les_messages_de_chat_n_ont_pas_de_pied_logo_ni_de_troncature_ajoutee`, `test_le_message_d_alerte_tient_en_quelques_lignes` |
| Alert share respects weighted X 280 / Bluesky 300 and always points Details to the self-hosted daily page with the first alert's `#alerte-CVE-…` anchor (also for a valid article link): exactly one URL, no competing Code/repo link; Telegram uses the same page | `test_le_payload_d_alerte_est_borne_et_pointe_la_page_du_jour`, `test_un_titre_trop_long_est_tronque_dans_les_limites`, `test_un_lien_trop_long_pour_bluesky_retombe_sur_la_page_du_jour` |
| An alert never exposes another article's URL or a non-http/newline-injected URL; only the safe self-hosted page leaves | `test_un_premier_lien_invalide_n_emprunte_pas_le_lien_du_second_article`, `test_un_lot_sans_lien_http_retombe_sur_la_page_du_jour`, `test_une_url_injectee_ou_un_saut_de_ligne_est_ignore` |
| The vendored engine carries the anchored single-link alert share, compact KEV/CVE+keyword line and short-link fallback, plus the `alertes_publiees.json` history name | `test_la_copie_vendorisee_partage_les_alertes_vers_la_page_auto_hebergee` |
| HTML summaries follow one rule for every score: at most 240 characters on a sentence or word boundary, no duplicate title, VulnCheck provenance kept with an explicit missing-description sentinel even after enrichment, GitHub description preferred over the truncated summary; delivered alerts carry an optional bounded `resume` while v1 history stays readable | `test_le_resume_court_est_affiche_pour_tous_les_niveaux`, `test_un_resume_trop_long_est_coupe_proprement_sous_le_plafond`, `test_un_detail_vulncheck_sans_description_dit_qu_il_n_y_en_a_pas`, `test_github_advisory_description_fournit_un_resume_borne_au_lieu_du_summary`, `test_la_copie_vendorisee_borne_le_resume_html_pour_tous_les_niveaux`, `test_une_alerte_livree_est_ecrite_avec_ses_faits_et_liens_surs` |
| A chat batch lists several alerts as identifier + four/five keywords with one short link; failure of is.gd keeps the full URL; bounded public GET and five-second read budget are pinned | `test_le_message_chat_groupe_trois_alertes_et_un_seul_lien_court`, `test_le_raccourcisseur_garde_l_url_complete_si_le_service_echoue`, `test_le_raccourcisseur_lit_160_octets_avec_le_delai_restant_sur_le_get_public` |
| Chat alerts use the user's X template (`🚨 New Cybersecurity alerts`, at most three `- KEV CVE-…:` keyword lines, `+N more on the page`, one `Details:` short link, no timestamp, with genuinely pending alerts counted separately as `+N more in the next alert`); AI chat uses the same cap and an explicit Orca CC BY 4.0 footer; the vendored pin and the Bluesky/X social composer keep it | `test_le_message_chat_reprend_le_gabarit_x_de_la_capture`, `test_l_entete_d_alerte_est_celle_du_modele_x_sans_horodatage`, `test_le_chat_orca_plafonne_a_trois_lignes_et_garde_l_attribution`, `test_la_copie_vendorisee_partage_les_alertes_vers_la_page_auto_hebergee`, `test_l_alerte_x_et_bluesky_sont_en_anglais_et_sous_la_limite` |
| Alert and daily share use a short URL; is.gd HTTP failure falls back to TinyURL, a bad/foreign/not-shorter response is refused, both failing gives one cached full-URL fallback shared by daily HTML/text/JSON, and the vendored pin keeps the daily-mail behavior | `test_le_message_d_alerte_utilise_le_repli_court_et_non_l_url_complete`, `test_le_raccourcisseur_bascule_sur_tinyurl_si_isgd_est_indisponible`, `test_le_mail_quotidien_utilise_le_lien_court_dans_le_html_et_le_texte`, `test_le_partage_quotidien_raccourcit_le_lien_des_textes_et_des_intentions`, `test_le_mail_quotidien_garde_le_meme_repli_si_les_deux_services_sont_en_panne`, `test_un_lien_plus_long_que_l_original_n_est_jamais_accepte`, `test_la_copie_vendorisee_raccourcit_le_partage_quotidien_et_ses_replis` |

## Source status

The three cases below live in the engine's `tests/test_ransomware_taxii.py`; the vendor pin
that the application ships is guarded by `tests/test_engine_compat.py`.

| Case | Test |
|---|---|
| Ransomware.live PRO TAXII may answer `{"more": false}` without `objects` for an empty page: it is a success, even when an empty envelope still has `more`/`next`; a non-list `objects` remains a logged format error | `test_le_taxii_accepte_une_page_vide_sans_cle_objects`, `test_le_taxii_accepte_une_enveloppe_vide_qui_pagine_encore`, `test_un_format_taxii_invalide_reste_une_erreur_journalisee` |
| The vendored engine (not only the engine repository) accepts `{"more":false}` as an empty successful envelope, without network | `test_la_copie_vendorisee_accepte_une_enveloppe_taxii_vide` |
| FrenchBreaches keeps its main feed and an official blog fallback; a 403, an unreadable 200 HTML page or a relative link from the fallback is handled correctly without marking a move; a failing fallback returns both errors and classification still sees the primary 403 | `test_frenchbreaches_garde_son_flux_principal_avec_un_secours_officiel`, `test_le_flux_officiel_de_secours_est_essaye_si_le_principal_renvoie_403`, `test_si_le_secours_echoue_aussi_l_erreur_reste_visible`, `test_un_principal_200_html_illisible_declenche_aussi_le_secours`, `test_les_liens_relatifs_du_secours_suivent_l_url_qui_a_servi` |
| Zataz is reactivated after the Cloudflare challenge subsided; the active RSS count and README/launch/cost counters follow the engine (206 attempted fully enabled, 205 with optional VulDB off) | `test_zataz_est_reactive_apres_la_fin_du_challenge_cloudflare`, `test_le_readme_derive_ses_compteurs_du_moteur_epingle`, `test_launch_annonce_le_bon_nombre_de_sources` |
| Ransomfeed.it (public JSON API, unverified claims) and ThreatCluster (dark-web RSS) are low-weight secondary sources; the engine registers them, filters fields/dates, labels claims unverified, fixes their score at 1 from free text and excludes them from automatic alert selection even at high score | `test_ransomfeed_est_une_source_api_gratuite_de_poids_prudent`, `test_threatcluster_est_un_flux_darkweb_de_poids_prudent`, `test_collect_ransomfeed_garde_les_revendications_recentes_et_ecarte_le_reste`, `test_collect_ransomfeed_respecte_le_marqueur_deja_vu_et_le_format`, `test_collect_rss_marque_threatcluster_non_verifie_et_ne_score_pas_son_texte`, `test_une_revendication_ne_declenche_jamais_une_alerte_seule` |
| MalwareBazaar groups 24 h distinct labelled samples by case-insensitive family, ranks by score/count/date, keeps volume across corroboration/alert/top sorting, and triggers only at ≥50 samples; below 50 stays under the alert floor; canonical weekly links prevent spelling-case duplicate alerts; duplicate hashes keep newest occurrence | `test_famille_a_large_diffusion_regroupee_classee_et_selectionnee_pour_alerte`, `test_le_seuil_de_masse_exige_50_echantillons_distincts_pas_un_nom_de_famille`, `test_le_volume_departage_les_scores_egaux_apres_corroboration_et_pour_l_alerte`, `test_le_lien_de_famille_est_hebdomadaire_en_alerte_et_quotidien_en_rapport`, `test_un_hash_duplique_est_compte_avec_son_occurrence_la_plus_recente` |
| One shared abuse.ch Auth-Key is declared/validated/forwarded; legacy four per-service keys are unified (same values or warning on conflict) and normalized results persist only when migration is requested | `test_une_seule_cle_abusech_est_declaree_validee_et_transmise`, `test_une_cle_abusech_absente_ne_cree_pas_de_variable_env`, `test_unifier_cles_abusech_migre_les_quatre_anciens_noms`, `test_charger_jetons_normalise_et_persiste_la_migration` |
| AlienVault OTX has its own validated encrypted key, forwarded via the eighth secret-pipe variable, and an empty key adds no environment variable | `test_la_cle_otx_est_declaree_validee_et_transmise_par_le_tube`, `test_une_cle_otx_absente_ne_cree_pas_de_variable_env` |
| OTX is an optional bounded read-only pulse collector: no key means no call; public TLP white/clear recent pulses only, HTML stripped and key masked before truncation, an id reflecting the key is dropped before any link/render, one article per pulse with fixed weight 1, never an alert even at forced high score; redirects/HTTP errors/oversized payload refuse safely; the measured 36 KB scale is accepted below the 2 MB cap | `test_otx_sans_cle_est_inactif_et_declare_prudent`, `test_otx_lit_les_pulses_publics_white_ou_clear_et_ecarte_le_reste`, `test_otx_borne_et_masque_les_textes_tiers_avant_troncature`, `test_otx_refuse_les_redirections_les_erreurs_http_et_les_formats_inattendus`, `test_otx_refuse_un_corps_au_dela_du_plafond_et_accepte_l_echelle_mesuree`, `test_otx_refuser_redirections_renvoie_la_reponse_sans_second_appel`, `test_otx_ecarte_un_identifiant_qui_reflete_la_cle_avant_tout_rendu` |
| The vendored engine carries the FrenchBreaches official fallback, reactivates Zataz after the challenge, and leaves 188 active RSS feeds out of 190 (SEC EDGAR now counts as a collector; 208 catalogue, 206 attempted, 201 without optional keys or VulDB enabled) | `test_la_copie_vendorisee_porte_le_repli_frenchbreaches_et_reactive_zataz` |
| The vendored engine carries the official-incident channel: the OpenAI News feed, SEC EDGAR 8-K Item 1.05 as a date-range collector (`efts.sec.gov`, `EDGAR_DAYS`, weight kept), the Google disclosure recognised and advice titles excluded | `test_la_copie_vendorisee_porte_le_canal_des_divulgations_officielles` |
| SEC hosts require a declared `User-Agent`: the engine builds `SecDailyBrief/<version> (<contact>)` from `EMAIL_USER` (never from a tracked file, never with a project URL — the RFC 9110 form is refused), sends it only to `sec.gov` hosts, tries no second agent on a 403, declares nothing without a contact and reports `403 SEC: undeclared tool` instead of a network retry | `test_l_agent_declare_ne_porte_que_le_nom_du_logiciel_et_un_contact`, `test_un_contact_invalide_n_est_jamais_declare`, `test_seul_l_hote_declare_recoit_cet_agent`, `test_un_403_de_la_sec_ne_declenche_aucun_second_agent`, `test_un_403_ailleurs_garde_le_repli_d_agent`, `test_la_raison_courte_nomme_le_403_de_la_sec` |
| EDGAR Item 1.05 is read over a date range: the search URL encodes spaces as `%20` (a `+` answers 500), `hits.total` is read as an integer and as `{"value": …}`, a filing is kept only when `items` declares 1.05 (an exhibit mention drops it), one article per accession on the primary document, the Archives link is exact, the window is `EDGAR_DAYS` and never narrower than the report window, pagination is bounded and a SEC 403 is named without a second agent | `test_l_url_de_recherche_encode_l_espace_sans_plus`, `test_un_depot_du_dimanche_est_vu_au_passage_du_lundi`, `test_le_total_est_lu_dans_les_deux_formes`, `test_un_exhibit_qui_mentionne_l_item_ne_fait_pas_un_depot`, `test_le_lien_pointe_le_document_principal_dans_les_archives`, `test_une_divulgation_edgar_garde_sa_priorite_d_alerte`, `test_la_pagination_suit_le_total_jusqu_a_la_derniere_page`, `test_un_403_de_la_sec_rend_une_erreur_nommee_sans_repli` |
| The offline checker neutralises every active collector in its quiet-day scenario — a collector added without a line there would reach the network during a check that must stay offline (found when EDGAR became a collector) | `test_chaque_collecteur_actif_est_neutralise_dans_le_jour_calme` |
| VulDB RSS is optional and needs no API key: disabled means no call and no state file; only `Risk: critical` CVEs with official link, valid date and CVE are retained; HTML is stripped/bounded, attribution CC BY-NC-SA 4.0 is in the source name, fixed score 1 and never an alert alone; misses/HTTP errors/oversized body leave state alone; cache is versioned, bounded 4 000 entries and 72 h, corrupt state restarts cleanly; hourly cache deduplicates and feeds the daily window while the alert pass returns only new entries, stack filter does not lose cached entries; `--vuldb` polls without SMTP or email | `test_vuldb_est_optionnel_sans_cle_et_ne_fait_aucun_appel_si_desactive`, `test_vuldb_garde_seulement_les_cve_critical_recentes_et_les_attribue`, `test_vuldb_memoire_horaire_deduplique_et_alimente_le_rapport_quotidien`, `test_vuldb_filtre_stack_optionnel_sans_perdre_les_entrees_vues`, `test_vuldb_plafonne_le_corps_et_signale_les_pannes_sans_ecrire`, `test_vuldb_etat_borne_purge_les_vieux_et_supporte_un_fichier_corrompu`, `test_le_mode_vuldb_dedie_sonde_sans_courriel_et_sans_config_smtp`, `test_le_mode_vuldb_desactive_ne_sonde_rien` |
| VulDB app options default off/stack-on, config round-trip, runner flags and mode, checkbox saved, state erased, dedicated `SecDailyBrief-VulDB` hourly task installed only when enabled (`--vuldb --planifie`, no mail flags) and removed otherwise, vendored pin exposes collector/mode; both official uninstallers remove the VulDB task | `test_vuldb_desactive_par_defaut_avec_filtre_stack_actif`, `test_vuldb_options_font_un_aller_retour_dans_config_json`, `test_le_lanceur_transmet_les_options_vuldb_au_moteur`, `test_le_mode_dedie_vuldb_existe_sans_exiger_de_mot_de_passe`, `test_les_options_vuldb_sont_enregistrees_dans_le_brouillon`, `test_la_tache_vuldb_horaire_suit_l_option_et_ne_declenche_aucun_mail`, `test_effacer_donnees_retire_la_memoire_vuldb`, `test_la_copie_vendorisee_porte_le_collecteur_vuldb_optionnel_sans_credit`, `test_le_moteur_vendorise_ne_laisse_pas_vuldb_evincer_un_article_fort`, `test_les_desinstalleurs_officiels_retirent_la_tache_vuldb` |
| Release workflow sends the full eight-key secret-tube charge for Windows and Linux; a regression test compares both JSON payloads to `__main__._CLES_SECRETES` (an earlier release run built archives but failed this check before publication) | `test_les_charges_completes_du_workflow_release_couvrent_toutes_les_cles` |

## Not covered, and why

- **A longer stream whose first 64 KiB form a complete document is read whole.** The cap bounds
  the read, not the payload; the parent writes one document and closes. Named in the comment above
  `TAILLE_MAX_TUBE`, in `src/secdailybrief/__main__.py`. No issue: assumed.
- **What the Linux plaintext fallback tells the user** is decided (issue #92, closed): the
  diagnostic reports it as an *avertissement* and `docs/PROTECTION.md` names the three storage
  cases. No test asserts what the *window* displays - the doctor's status is what is frozen.
- **A false negative in the network preflight** is measured (10 December 2026, recorded in the
  handover) rather than tested: the probe is a real network call, and issue #93, closed, accepted
  the two-hour retry window as the mitigation.
- **The graphical interface** is covered by smoke tests (`tests/test_app_smoke.py`) but not by a
  real window on a real desktop, nor by screenshots. No issue: assumed.
- **An IDN webhook host in Unicode** (`http://hé.example`) is refused: the host rule accepts DNS
  labels in ASCII. Its punycode form (`http://xn--…`) is accepted and is the documented
  workaround. Frozen by `test_un_hote_unicode_est_refuse_le_punycode_passe` and by the
  compatibility test, which reads the vendored engine. No issue: fail closed, with a workaround.
