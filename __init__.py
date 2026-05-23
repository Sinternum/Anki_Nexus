"""
Anki Nexus — Gamification & UI Redesign v1.0
Interface gaming moderne, système XP/niveaux/succès/streaks.
"""

import os
import json
import math
import random
import urllib.parse
import hashlib
import shutil
import base64
import mimetypes
import time as _nx_time
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional, List, Tuple, Dict, Any

from aqt import mw, gui_hooks
from aqt.qt import *
from aqt.utils import tooltip, showInfo, qconnect
from aqt.deckbrowser import DeckBrowser

# ═══════════════════════════════════════════════════════════
# CONSTANTES
# ═══════════════════════════════════════════════════════════

ADDON_DIR = Path(__file__).parent
VERSION = "1.0.0"

TITLES = [
    (0,   "Novice"),
    (3,   "Apprenti"),
    (7,   "Étudiant"),
    (12,  "Érudit"),
    (18,  "Adepte"),
    (25,  "Expert"),
    (35,  "Maître"),
    (50,  "Grand Maître"),
    (70,  "Sage"),
    (100, "Légendaire"),
]

ACHIEVEMENTS = [
    {"id": "first_review",   "name": "Premiers Pas",       "desc": "Première révision complétée",          "icon": "🌟", "xp": 50,   "cat": "general"},
    {"id": "reviews_10",     "name": "C'est parti !",       "desc": "10 révisions complétées",              "icon": "📚", "xp": 50,   "cat": "general"},
    {"id": "reviews_50",     "name": "Régulier",            "desc": "50 révisions complétées",              "icon": "💪", "xp": 100,  "cat": "general"},
    {"id": "reviews_100",    "name": "Club des 100",        "desc": "100 révisions complétées",             "icon": "💯", "xp": 200,  "cat": "general"},
    {"id": "reviews_500",    "name": "Cinq Cents",          "desc": "500 révisions complétées",             "icon": "🏅", "xp": 400,  "cat": "general"},
    {"id": "reviews_1000",   "name": "Millier",             "desc": "1 000 révisions complétées",           "icon": "🏆", "xp": 800,  "cat": "general"},
    {"id": "reviews_5000",   "name": "Cinq Mille",          "desc": "5 000 révisions complétées",           "icon": "💎", "xp": 2000, "cat": "general"},
    {"id": "reviews_10000",  "name": "Dix Mille",           "desc": "10 000 révisions complétées",          "icon": "👑", "xp": 5000, "cat": "general"},
    {"id": "streak_3",       "name": "En Forme",            "desc": "Streak de 3 jours",                    "icon": "🔥", "xp": 75,   "cat": "streak"},
    {"id": "streak_7",       "name": "Guerrier de la Semaine","desc": "Streak de 7 jours",                  "icon": "⚔️", "xp": 200,  "cat": "streak"},
    {"id": "streak_14",      "name": "Deux Semaines",       "desc": "Streak de 14 jours",                   "icon": "🌊", "xp": 400,  "cat": "streak"},
    {"id": "streak_30",      "name": "Mois de Maître",      "desc": "Streak de 30 jours",                   "icon": "🌙", "xp": 1000, "cat": "streak"},
    {"id": "streak_100",     "name": "Centurion",           "desc": "Streak de 100 jours",                  "icon": "🛡️", "xp": 5000, "cat": "streak"},
    {"id": "streak_365",     "name": "Une Année Entière",   "desc": "Streak de 365 jours",                  "icon": "🌟", "xp": 20000,"cat": "streak"},
    {"id": "level_5",        "name": "Étoile Montante",     "desc": "Atteindre le niveau 5",                "icon": "⭐", "xp": 100,  "cat": "level"},
    {"id": "level_10",       "name": "Dédié",               "desc": "Atteindre le niveau 10",               "icon": "🎯", "xp": 200,  "cat": "level"},
    {"id": "level_20",       "name": "Passionné",           "desc": "Atteindre le niveau 20",               "icon": "🔮", "xp": 500,  "cat": "level"},
    {"id": "level_35",       "name": "Élite",               "desc": "Atteindre le niveau 35",               "icon": "💎", "xp": 1000, "cat": "level"},
    {"id": "level_50",       "name": "Légende",             "desc": "Atteindre le niveau 50",               "icon": "👑", "xp": 2000, "cat": "level"},
    {"id": "early_bird",     "name": "Lève-Tôt",            "desc": "Réviser avant 7h du matin",            "icon": "🌅", "xp": 100,  "cat": "special"},
    {"id": "night_owl",      "name": "Noctambule",          "desc": "Réviser après 23h",                    "icon": "🦉", "xp": 100,  "cat": "special"},
    {"id": "perfect_session","name": "Session Parfaite",    "desc": "100% de bonnes réponses (10+ cartes)",  "icon": "✨", "xp": 150,  "cat": "special"},
    {"id": "speed_demon",    "name": "Démon de Vitesse",    "desc": "50 cartes en moins de 10 minutes",     "icon": "⚡", "xp": 200,  "cat": "special"},
    {"id": "goal_complete",  "name": "Champion Quotidien",  "desc": "Objectif journalier atteint",           "icon": "🎯", "xp": 100,  "cat": "goal"},
    {"id": "goal_7_streak",  "name": "Constance",           "desc": "Objectif atteint 7 jours de suite",    "icon": "🎪", "xp": 500,  "cat": "goal"},
    {"id": "goal_30_streak", "name": "Machine",             "desc": "Objectif atteint 30 jours de suite",   "icon": "🤖", "xp": 2000, "cat": "goal"},
    {"id": "new_100",        "name": "Explorateur",         "desc": "100 nouvelles cartes apprises",         "icon": "🗺️", "xp": 200,  "cat": "general"},
    {"id": "new_500",        "name": "Grand Explorateur",   "desc": "500 nouvelles cartes apprises",         "icon": "🧭", "xp": 500,  "cat": "general"},
    {"id": "coins_100",      "name": "Épargnant",           "desc": "Accumuler 100 pièces",                  "icon": "🪙", "xp": 100,  "cat": "special"},
    {"id": "coins_500",      "name": "Riche",               "desc": "Accumuler 500 pièces",                  "icon": "💰", "xp": 300,  "cat": "special"},
]

# Themes are registered in the themes/ subpackage.
from .themes import THEMES, get_theme_css, hex_to_rgb as _hex_to_rgb, rgba as _rgba


MOTIVATIONAL_MESSAGES = [
    "Chaque carte révisée forge un chemin vers la maîtrise.",
    "La régularité est la clé de l'apprentissage durable.",
    "De petits progrès chaque jour mènent à de grands résultats.",
    "Ton futur toi te remercie d'étudier aujourd'hui.",
    "La connaissance se cumule comme des intérêts.",
    "Le meilleur moment de réviser, c'est maintenant.",
    "Chaque révision renforce une connexion neuronale.",
    "Tu construis quelque chose d'extraordinaire, carte après carte.",
    "L'apprentissage est la seule compétence qui améliore toutes les autres.",
    "Progrès, pas perfection.",
    "La discipline d'aujourd'hui est la liberté de demain.",
    "Même les experts ont commencé comme débutants.",
    "Répéter, c'est apprendre. Vraiment apprendre.",
    "Chaque bonne réponse est une victoire.",
]

DECK_EMOJIS = ["📚", "🧠", "🌍", "🔬", "📐", "🎵", "💻", "🏛️", "🌿", "🎨", "⚗️", "📝", "🔭", "🎭", "🏆", "🎲", "🦋", "🌺"]
LEVEL_XP_BASE = 120
LEVEL_XP_GROWTH = 1.38

# ═══════════════════════════════════════════════════════════
# INTERNATIONALISATION
# ═══════════════════════════════════════════════════════════

TRANSLATIONS = {
    "en": {
        # HUD / labels
        "Streak": "Streak", "Pièces": "Coins", "XP Auj.": "XP Today", "Prêt": "Ready", "Pause": "Break", "Démarrer": "Start", "Réinitialiser": "Reset", "session(s)": "session(s)", "Pomodoro": "Pomodoro", "Focus": "Focus",
        "Config": "Settings", "Réglages": "Options",
        "Objectif Quotidien": "Daily Goal",
        "Objectif atteint !": "Goal reached!",
        "révisions": "reviews",
        # Toolbar
        "Réviser": "Study", "Ajouter": "Add", "Parcourir": "Browse",
        "Stats": "Stats", "Sync": "Sync", "Nouveau Deck": "New Deck",
        "Succès": "Achievements", "Rechercher…": "Search…",
        # Cards
        "Tout réviser": "Study all", "À jour": "Up to date",
        "Dues": "Due", "App.": "Lrn", "Nv.": "New",
        "sous-deck": "subdeck", "sous-decks": "subdecks",
        # Breadcrumb
        "Paquets": "Decks", "Retour": "Back",
        # Bottom bar
        "Partages": "Shared", "Créer un paquet": "Create deck", "Importer": "Import",
        # Stats panel
        "Statistiques": "Statistics",
        "Révisions totales": "Total reviews",
        "Meilleur streak": "Best streak",
        "Nouvelles cartes": "New cards",
        "Précision (auj.)": "Accuracy (today)",
        "XP Total": "Total XP",
        "Sessions parfaites": "Perfect sessions",
        # Achievements
        "débloqués": "unlocked",
        "Révisez pour gagner des succès !": "Review cards to earn achievements!",
        "Voir tous les succès": "View all achievements",
        # Empty state
        "Aucun paquet trouvé": "No decks found",
        "Créez votre premier paquet ci-dessous": "Create your first deck below",
        # Context menu
        "Étudier ce deck": "Study this deck",
        "Parcourir les cartes": "Browse cards",
        "Renommer…": "Rename…",
        "Renommer (avec parents)…": "Rename (full path)…",
        "Options du deck…": "Deck options…",
        "Exporter…": "Export…",
        "Vider les cartes apprises": "Empty learned cards",
        "Supprimer": "Delete",
        "Renommer le deck": "Rename deck",
        "Nouveau nom": "New name",
        "Nouveau nom complet (utiliser :: pour les parents)": "New full name (use :: for parents)",
        "Supprimer le deck": "Delete deck",
        "Choisir une icône pour le deck": "Choose a deck icon",
        "Définir l'icône du deck…": "Set deck icon…",
        "Supprimer l'icône du deck": "Remove deck icon",
        # Card titles
        "Cliquez pour ouvrir les sous-decks": "Click to open subdecks",
        # Heatmap
        "Activité de révision": "Review activity",
        "révisions au total": "total reviews",
        "Aujourd'hui": "Today",
        "Moins": "Less", "Plus": "More",
        # Quotes header
        "j": "d",  # days suffix

        # ═══════════════════════════════════════════════════════════
        # SETTINGS DIALOG & MENU
        # ═══════════════════════════════════════════════════════════
        "Anki Nexus — Paramètres": "Anki Nexus — Settings",
        "Apparence": "Appearance",
        "Gamification": "Gamification",
        "Affichage": "Display",
        "Sons": "Sounds",
        "Icônes": "Icons",
        "Profil": "Profile",
        "Avancé": "Advanced",

        # Tab 1: Appearance
        "Langue / Language :": "Language:",
        "Langue de l'interface": "Interface language",
        "Thème :": "Theme:",
        "Couleurs de l'interface": "Interface colors",
        "Taille de police :": "Font size:",
        "Petit": "Small",
        "Moyen": "Medium",
        "Grand": "Large",
        "Style des cartes :": "Card style:",
        "Arrondi": "Rounded",
        "Carré": "Sharp",
        "Pilule": "Pill",
        "Vitesse d'animation :": "Animation speed:",
        "Lent": "Slow",
        "Normal": "Normal",
        "Rapide": "Fast",
        "Motif de fond :": "Background pattern:",
        "Points": "Dots",
        "Grille": "Grid",
        "Aucun": "None",
        "— Fond d'écran personnalisé —": "— Custom Background Image —",
        "Chemin d'une image (laisser vide pour aucun)": "Image path (leave empty for none)",
        "Parcourir…": "Browse...",
        "Choisir une image de fond": "Choose a background image",
        "Effacer": "Clear",
        "Image de fond :": "Background image:",
        "Opacité du fond :": "Background opacity:",
        "Visibilité de l'image (0 = invisible, 100 = pleine)": "Image visibility (0 = invisible, 100 = full)",
        "Flou du fond :": "Background blur:",
        "Flou gaussien sur l'image (0 = net)": "Gaussian blur on image (0 = sharp)",
        "Activer les effets lumineux": "Enable glow effects",
        "Mode compact (decks plus petits)": "Compact mode (smaller decks)",
        "Activer les animations": "Enable animations",

        # Tab 2: Gamification
        "Multiplicateur XP :": "XP Multiplier:",
        "Multiplie tous les gains d'XP": "Multiplies all XP gains",
        "— XP par type de réponse —": "— XP per Answer Type —",
        "XP — Encore :": "XP — Again:",
        "XP — Difficile :": "XP — Hard:",
        "XP — Bien :": "XP — Good:",
        "XP — Facile :": "XP — Easy:",
        "XP — Nouvelle carte :": "XP — New card:",
        "— Bonus ─": "— Bonuses —",
        "XP — Bonus de streak :": "XP — Streak bonus:",
        "XP — Objectif quotidien :": "XP — Daily goal:",
        "Pièces par 100 XP :": "Coins per 100 XP:",
        "— Objectifs ─": "— Goals —",
        "Objectif révisions/jour :": "Review goal/day:",
        "Objectif nouvelles cartes/jour :": "New cards goal/day:",

        # Tab 3: Display
        "Afficher le streak dans le HUD": "Show streak in HUD",
        "Afficher les pièces dans le HUD": "Show coins in HUD",
        "Afficher le niveau": "Show level",
        "Afficher le panneau statistiques/succès": "Show stats/achievements panel",
        "Afficher les compteurs sur les decks": "Show deck review counters",
        "Afficher les anneaux de progression": "Show progress rings",
        "Afficher les messages motivants": "Show motivational messages",
        "Notifications de succès": "Achievement notifications",

        # Tab 4: Sounds
        "Activer les effets sonores": "Enable sound effects",
        "Volume :": "Volume:",
        "— Catégories de sons —": "— Sound Categories —",
        "Sons de réponse (clic, click_1/2/3)": "Answer sounds (click, click_1/2/3)",
        "Navigation (ouvrir/retour/accueil)": "Navigation (open/back/home)",
        "Succès, objectifs et level-up": "Achievements, goals & level-up",
        "Gain de pièces": "Coin gains",
        "Sync terminée": "Sync completed",
        "Ouverture de fenêtres (paramètres, succès)": "Window open (settings, achievements)",
        "Tester :": "Test:",
        "Clic": "Click",
        "Navig.": "Nav.",
        "Home": "Home",
        "Succès": "Success",
        "Level up": "Level up",
        "Pièce": "Coin",
        "Sync": "Sync",
        "— Personnalisation du thème —": "— Theme Customization —",
        "Tester": "Test",
        "Charger (.wav, .mp3)": "Upload (.wav, .mp3)",
        "Charger": "Upload",
        "Réinitialiser": "Reset",
        "Clic principal": "Main click",
        "Clic doux": "Soft click",
        "Clic alternatif 1": "Alternative click 1",
        "Clic alternatif 2": "Alternative click 2",
        "Clic alternatif 3": "Alternative click 3",
        "Navigation": "Navigation",
        "Retour Accueil (🏠)": "Back Home (🏠)",
        "Montée de niveau": "Level up",
        "Synchronisation terminée": "Sync completed",
        "Ouverture fenêtre": "Open window",
        "Fermeture fenêtre": "Close window",
        "Succès débloqué": "Achievement unlocked",
        "Remplissage XP": "XP bar fill",
        "Perso": "Custom",
        "Défaut": "Default",
        "Choisir un fichier son (.wav, .mp3)": "Choose a sound file (.wav, .mp3)",
        "Son personnalisé importé avec succès !": "Custom sound imported successfully!",
        "Impossible d'importer le son :": "Unable to import sound:",
        "Son réinitialisé par défaut.": "Sound reset to default.",
        "Impossible de réinitialiser le son :": "Unable to reset sound:",

        # Tab 5: Icons
        "Afficher le texte à côté des icônes": "Show text next to icons",
        "Arrondi des icônes :": "Icon corner radius:",
        "Charger (.png)": "Upload (.png)",
        "Bouton Accueil (🏠)": "Home button (🏠)",
        "Bouton Réviser (▶)": "Study button (▶)",
        "Bouton Ajouter (+)": "Add button (+)",
        "Bouton Parcourir (🔍)": "Browse button (🔍)",
        "Bouton Statistiques (📊)": "Stats button (📊)",
        "Bouton Synchroniser (🔄)": "Sync button (🔄)",
        "Bouton Nouveau Deck (📁)": "New Deck button (📁)",
        "Bouton Succès (🏆)": "Achievements button (🏆)",
        "Icône Streak (🔥)": "Streak icon (🔥)",
        "Icône Pièces (🪙)": "Coins icon (🪙)",
        "Icône XP (⚡)": "XP icon (⚡)",
        "Icône Réglages (⚙️)": "Settings icon (⚙️)",
        "Choisir une icône": "Choose an icon",
        "Format d'image non supporté ou corrompu.": "Unsupported or corrupted image format.",
        "Échec de l'enregistrement du fichier image.": "Failed to save image file.",
        "Icône importée et redimensionnée à 160x160 max !": "Icon imported and resized to 160x160 max!",
        "Impossible d'importer l'icône :": "Unable to import icon:",
        "Icône réinitialisée.": "Icon reset.",
        "Impossible de réinitialiser l'icône :": "Unable to reset icon:",

        # Tab 6: Profile
        "Nom affiché :": "Display name:",
        "Type d'avatar :": "Avatar type:",
        "Emoji": "Emoji",
        "Image personnalisée": "Custom image",
        "Emoji avatar :": "Avatar emoji:",
        "Un seul emoji (ex: 🧠 🦊 🐉 🌙)": "Single emoji (e.g., 🧠 🦊 🐉 🌙)",
        "Image avatar :": "Avatar image:",
        "Aucune image sélectionnée": "No image selected",
        "Choisir une image de profil": "Choose a profile image",
        "─── Réinitialisation ───": "─── Reset ───",
        "Réinitialiser les données de gamification": "Reset gamification data",
        "Réinitialiser ?": "Reset?",
        "Voulez-vous vraiment supprimer toutes les données de gamification ?\n(XP, niveaux, succès, streak…)\n\nCette action est irréversible.": "Are you sure you want to delete all gamification data?\n(XP, levels, achievements, streak...)\n\nThis action is irreversible.",
        "Données réinitialisées.": "Data reset.",
        "Progression :": "Progress:",
        "Niveau :": "Level:",
        "XP Total :": "Total XP:",
        "Révisions :": "Reviews:",
        "Succès :": "Achievements:",

        # Tab 7: Advanced
        "Heure Lève-Tôt (avant X h) :": "Early Bird hour (before X h):",
        "Heure Noctambule (après X h) :": "Night Owl hour (after X h):",
        "Démon de Vitesse — Cartes :": "Speed Demon — Cards:",
        "Démon de Vitesse — Minutes :": "Speed Demon — Minutes:",
        "XP Session Parfaite :": "Perfect Session XP:",
        "Activer Anki Nexus (décocher = interface Anki par défaut)": "Enable Anki Nexus (uncheck = default Anki interface)",

        # Global tools menu & generic
        "Anki Nexus — Succès": "Anki Nexus — Achievements",
        "Erreur": "Error",
        "Fermer": "Close",

        # Achievements Dialog
        "🏆 Succès — Anki Nexus": "🏆 Achievements — Anki Nexus",
        "débloqués": "unlocked",
        "Général": "General",
        "Streaks": "Streaks",
        "Niveaux": "Levels",
        "Spéciaux": "Specials",
        "Objectifs": "Goals",

        # Achievements names & descriptions
        "Premiers Pas": "First Steps",
        "Première révision complétée": "First review completed",
        "C'est parti !": "Here we go!",
        "10 révisions complétées": "10 reviews completed",
        "Régulier": "Regular",
        "50 révisions complétées": "50 reviews completed",
        "Club des 100": "100 Club",
        "100 révisions complétées": "100 reviews completed",
        "Cinq Cents": "Five Hundred",
        "500 révisions complétées": "500 reviews completed",
        "Millier": "Thousand",
        "1 000 révisions complétées": "1,000 reviews completed",
        "Cinq Mille": "Five Thousand",
        "5 000 révisions complétées": "5,000 reviews completed",
        "Dix Mille": "Ten Thousand",
        "10 000 révisions complétées": "10,000 reviews completed",
        "En Forme": "In Shape",
        "Streak de 3 jours": "3-day streak",
        "Guerrier de la Semaine": "Week Warrior",
        "Streak de 7 jours": "7-day streak",
        "Deux Semaines": "Two Weeks",
        "Streak de 14 jours": "14-day streak",
        "Mois de Maître": "Master Month",
        "Streak de 30 jours": "30-day streak",
        "Centurion": "Centurion",
        "Streak de 100 jours": "100-day streak",
        "Une Année Entière": "A Whole Year",
        "Streak de 365 jours": "365-day streak",
        "Étoile Montante": "Rising Star",
        "Atteindre le niveau 5": "Reach level 5",
        "Dédié": "Dedicated",
        "Atteindre le niveau 10": "Reach level 10",
        "Passionné": "Passionate",
        "Atteindre le niveau 20": "Reach level 20",
        "Élite": "Elite",
        "Atteindre le niveau 35": "Reach level 35",
        "Légende": "Legend",
        "Atteindre le niveau 50": "Reach level 50",
        "Lève-Tôt": "Early Bird",
        "Réviser avant 7h du matin": "Review before 7:00 AM",
        "Noctambule": "Night Owl",
        "Réviser après 23h": "Review after 11:00 PM",
        "Session Parfaite": "Perfect Session",
        "100% de bonnes réponses (10+ cartes)": "100% correct answers (10+ cards)",
        "Démon de Vitesse": "Speed Demon",
        "50 cartes en moins de 10 minutes": "50 cards in less than 10 minutes",
        "Champion Quotidien": "Daily Champion",
        "Objectif journalier atteint": "Daily goal reached",
        "Constance": "Consistency",
        "Objectif atteint 7 jours de suite": "Goal reached 7 days in a row",
        "Machine": "Machine",
        "Objectif atteint 30 jours de suite": "Goal reached 30 days in a row",
        "Explorateur": "Explorer",
        "100 nouvelles cartes apprises": "100 new cards learned",
        "Grand Explorateur": "Grand Explorer",
        "500 nouvelles cartes apprises": "500 new cards learned",
        "Épargnant": "Saver",
        "Accumuler 100 pièces": "Accumulate 100 coins",
        "Riche": "Rich",
        "Accumuler 500 pièces": "Accumulate 500 coins",

        # Motivational Messages
        "Chaque carte révisée forge un chemin vers la maîtrise.": "Every card reviewed builds a path to mastery.",
        "La régularité est la clé de l'apprentissage durable.": "Consistency is the key to lasting learning.",
        "De petits progrès chaque jour mènent à de grands résultats.": "Small progress every day leads to great results.",
        "Ton futur toi te remercie d'étudier aujourd'hui.": "Your future self thanks you for studying today.",
        "La connaissance se cumule comme des intérêts.": "Knowledge compounding works like interest.",
        "Le meilleur moment de réviser, c'est maintenant.": "The best time to review is now.",
        "Chaque révision renforce une connexion neuronale.": "Every review strengthens a neural connection.",
        "Tu construis quelque chose d'extraordinaire, carte après carte.": "You are building something extraordinary, card by card.",
        "L'apprentissage est la seule compétence qui améliore toutes les autres.": "Learning is the only skill that improves all others.",
        "Progrès, pas perfection.": "Progress, not perfection.",
        "La discipline d'aujourd'hui est la liberté de demain.": "Discipline today is freedom tomorrow.",
        "Même les experts ont commencé comme débutants.": "Even experts started as beginners.",
        "Répéter, c'est apprendre. Vraiment apprendre.": "To repeat is to learn. Truly learn.",
        "Chaque bonne réponse est une victoire.": "Every correct answer is a victory.",

        # Rank titles
        "Novice": "Novice",
        "Apprenti": "Apprentice",
        "Étudiant": "Student",
        "Érudit": "Scholar",
        "Adepte": "Adept",
        "Expert": "Expert",
        "Maître": "Master",
        "Grand Maître": "Grand Master",
        "Sage": "Sage",
        "Légendaire": "Legendary",

        # Exam widget
        "Examens à venir": "Upcoming Exams",
        "Faites un clic droit sur un paquet pour définir une date d examen.": "Right-click a deck to set an exam date.",
        "Terminé": "Done",
        "Aujourd hui !": "Today!",
        "cartes restantes": "cards remaining",
        "cartes": "cards",
        "jour": "day",
        "jours": "days",
        "pour tenir le rythme": "to keep pace",

        # Exam date dialog
        "Date d examen": "Exam Date",
        "Date d examen :": "Exam date:",
        "Étiquette (optionnel) :": "Label (optional):",
        "ex: Examen final, Partiel…": "e.g.: Final Exam, Midterm…",
        "Définir date d examen…": "Set exam date…",
        "Effacer la date d examen": "Clear exam date",

        # Deck actions
        "Retour à la racine des paquets": "Back to root decks",
        "Supprimer définitivement le deck et toutes ses cartes ?": "Permanently delete this deck and all its cards?",
        "Impossible de renommer :": "Unable to rename:",
        "Erreur lors de la suppression :": "Error while deleting:",
        "Erreur :": "Error:",
        "Erreur lors de la définition de l'icône :": "Error while setting icon:",
        "Erreur lors de la suppression de l'icône :": "Error while removing icon:",
    }
}


def _tr(s: str) -> str:
    """Translate a string based on the current language config."""
    cfg = _get_config()
    lang = cfg.get("language", "fr")
    if lang == "fr":
        return s
    return TRANSLATIONS.get(lang, {}).get(s, s)

# ═══════════════════════════════════════════════════════════
# MOTEUR DE GAMIFICATION
# ═══════════════════════════════════════════════════════════

class GamificationData:
    def __init__(self, path: Optional[Path]):
        self.path = path
        self.data = self._load()

    def _defaults(self) -> dict:
        return {
            "total_xp": 0, "level": 1, "streak": 0, "best_streak": 0,
            "last_review_date": None, "total_reviews": 0, "total_new_cards": 0,
            "reviews_today": 0, "new_today": 0, "correct_today": 0,
            "incorrect_today": 0, "last_date": None, "achievements": [],
            "coins": 0, "total_time_seconds": 0,
            "daily_goal_completed_dates": [], "goal_streak": 0,
            "session_cards": 0, "session_start": None,
            "perfect_sessions": 0, "xp_today": 0,
            "exam_dates": {},  # {deck_id_str: {"date": "YYYY-MM-DD", "label": "..."}}
            "pomodoro": {"focus_min": 25, "break_min": 5, "completed_today": 0, "last_date": None},
        }

    def _load(self) -> dict:
        if self.path and self.path.exists():
            try:
                with open(self.path, encoding="utf-8") as f:
                    data = json.load(f)
                for k, v in self._defaults().items():
                    if k not in data:
                        data[k] = v
                return data
            except Exception:
                pass
        return self._defaults()

    def save(self):
        if not self.path:
            return
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def _check_new_day(self):
        today = str(date.today())
        if self.data.get("last_date") != today:
            self.data["reviews_today"] = 0
            self.data["new_today"] = 0
            self.data["correct_today"] = 0
            self.data["incorrect_today"] = 0
            self.data["xp_today"] = 0
            self.data["last_date"] = today

    def _update_streak(self):
        today = str(date.today())
        yesterday = str(date.today() - timedelta(days=1))
        last = self.data.get("last_review_date")
        if last == today:
            return
        if last == yesterday:
            self.data["streak"] += 1
        else:
            self.data["streak"] = 1
        if self.data["streak"] > self.data.get("best_streak", 0):
            self.data["best_streak"] = self.data["streak"]

    def add_xp(self, amount: int) -> int:
        cfg = _get_config()
        mult = cfg.get("xp_multiplier", 1.0)
        actual = max(1, int(amount * mult))
        self.data["total_xp"] += actual
        self.data["xp_today"] = self.data.get("xp_today", 0) + actual
        old_level = self.data["level"]
        self.data["level"] = _calc_level(self.data["total_xp"])
        coins_per_100 = cfg.get("coin_per_100xp", 1)
        self.data["coins"] += max(0, int(actual / 100 * coins_per_100))
        return actual, self.data["level"] > old_level  # (xp_gained, leveled_up)

    def record_review(self, ease: int, is_new: bool) -> List[dict]:
        self._check_new_day()
        self._update_streak()

        cfg = _get_config()
        xp_map = {1: cfg.get("xp_per_again", 5), 2: cfg.get("xp_per_hard", 10),
                  3: cfg.get("xp_per_good", 15), 4: cfg.get("xp_per_easy", 20)}
        base_xp = xp_map.get(ease, 10)

        if is_new:
            base_xp = cfg.get("xp_per_new_card", 12)
            self.data["total_new_cards"] += 1
            self.data["new_today"] += 1

        self.data["total_reviews"] += 1
        self.data["reviews_today"] += 1
        self.data["session_cards"] = self.data.get("session_cards", 0) + 1

        if ease >= 3:
            self.data["correct_today"] += 1
        else:
            self.data["incorrect_today"] += 1

        self.data["last_review_date"] = str(date.today())

        # Check special times
        hour = datetime.now().hour
        if hour < cfg.get("early_bird_hour", 7):
            self._maybe_unlock("early_bird")
        if hour >= cfg.get("night_owl_hour", 23):
            self._maybe_unlock("night_owl")

        # Speed demon tracking
        if self.data.get("session_start"):
            elapsed_min = (datetime.now().timestamp() - self.data["session_start"]) / 60
            req_cards = cfg.get("speed_demon_cards", 50)
            req_min = cfg.get("speed_demon_minutes", 10)
            if self.data["session_cards"] >= req_cards and elapsed_min <= req_min:
                self._maybe_unlock("speed_demon")

        self.add_xp(base_xp)
        new_achievements = self._check_achievements()
        self.save()
        return new_achievements

    def _maybe_unlock(self, ach_id: str) -> Optional[dict]:
        if ach_id in self.data.get("achievements", []):
            return None
        self.data.setdefault("achievements", []).append(ach_id)
        ach = next((a for a in ACHIEVEMENTS if a["id"] == ach_id), None)
        if ach:
            self.add_xp(ach["xp"])
            return ach
        return None

    def _check_achievements(self) -> List[dict]:
        unlocked = self.data.setdefault("achievements", [])
        new_ones = []
        d = self.data

        checks = [
            ("first_review",    d["total_reviews"] >= 1),
            ("reviews_10",      d["total_reviews"] >= 10),
            ("reviews_50",      d["total_reviews"] >= 50),
            ("reviews_100",     d["total_reviews"] >= 100),
            ("reviews_500",     d["total_reviews"] >= 500),
            ("reviews_1000",    d["total_reviews"] >= 1000),
            ("reviews_5000",    d["total_reviews"] >= 5000),
            ("reviews_10000",   d["total_reviews"] >= 10000),
            ("streak_3",        d["streak"] >= 3),
            ("streak_7",        d["streak"] >= 7),
            ("streak_14",       d["streak"] >= 14),
            ("streak_30",       d["streak"] >= 30),
            ("streak_100",      d["streak"] >= 100),
            ("streak_365",      d["streak"] >= 365),
            ("level_5",         d["level"] >= 5),
            ("level_10",        d["level"] >= 10),
            ("level_20",        d["level"] >= 20),
            ("level_35",        d["level"] >= 35),
            ("level_50",        d["level"] >= 50),
            ("new_100",         d["total_new_cards"] >= 100),
            ("new_500",         d["total_new_cards"] >= 500),
            ("coins_100",       d["coins"] >= 100),
            ("coins_500",       d["coins"] >= 500),
        ]

        for ach_id, cond in checks:
            if cond and ach_id not in unlocked:
                unlocked.append(ach_id)
                ach = next((a for a in ACHIEVEMENTS if a["id"] == ach_id), None)
                if ach:
                    new_ones.append(ach)
                    self.add_xp(ach["xp"])

        return new_ones

    def check_daily_goal(self) -> bool:
        cfg = _get_config()
        goal = cfg.get("daily_goal_reviews", 20)
        if self.data["reviews_today"] >= goal:
            today = str(date.today())
            if today not in self.data.get("daily_goal_completed_dates", []):
                self.data.setdefault("daily_goal_completed_dates", []).append(today)
                self.add_xp(cfg.get("xp_goal_completion", 100))
                yesterday = str(date.today() - timedelta(days=1))
                if yesterday in self.data.get("daily_goal_completed_dates", []):
                    self.data["goal_streak"] = self.data.get("goal_streak", 0) + 1
                else:
                    self.data["goal_streak"] = 1
                gs = self.data["goal_streak"]
                if gs >= 7:
                    self._maybe_unlock("goal_7_streak")
                if gs >= 30:
                    self._maybe_unlock("goal_30_streak")
                self._maybe_unlock("goal_complete")
                self.save()
                return True
        return False

    def start_session(self):
        self.data["session_cards"] = 0
        self.data["session_start"] = datetime.now().timestamp()
        self.data["correct_today"] = self.data.get("correct_today", 0)
        self.data["incorrect_today"] = self.data.get("incorrect_today", 0)

    def end_session(self) -> Optional[dict]:
        cards = self.data.get("session_cards", 0)
        correct = self.data.get("correct_today", 0)
        incorrect = self.data.get("incorrect_today", 0)
        if cards >= 10 and incorrect == 0:
            cfg = _get_config()
            bonus = cfg.get("perfect_session_bonus", 50)
            self.add_xp(bonus)
            self.data["perfect_sessions"] = self.data.get("perfect_sessions", 0) + 1
            self._maybe_unlock("perfect_session")
            self.save()
            return {"bonus": bonus}
        return None


# ═══════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════

gam_data: Optional[GamificationData] = None
_orig_deck_browser_show = None

# Navigation state: list of deck IDs from root to current. Empty = root view.
_nav_path: List[int] = []
_last_xp_animation_trigger: float = 0.0

# Render-level caches. Tree data and review history are expensive (full DB queries);
# navigating between decks does NOT change them so we can safely cache for a few seconds.
_render_cache = {
    "tree_data": None, "tree_data_ts": 0.0,
    "review_history": None, "review_history_ts": 0.0,
}
_CACHE_TTL_SECONDS = 5.0       # tree data — refresh frequently enough to feel "live"
_HEATMAP_TTL_SECONDS = 30.0    # heatmap — heavy SQL scan, rarely changes

# Background image cache (base64 data URL keyed by path).
_bg_url_cache = {}

# Visual signature of the toolbar/bottom: skip re-theming if unchanged.
_last_visual_sig: Optional[Tuple] = None
# Dirty flag: True means the bottom bar MUST be repainted on the next
# _custom_deck_browser_show call (e.g. after returning from reviewer/overview).
_bottom_dirty: bool = True


def _invalidate_render_cache() -> None:
    _render_cache["tree_data"] = None
    _render_cache["review_history"] = None


def _force_visual_refresh() -> None:
    global _last_visual_sig, _bottom_dirty, _nx_settings_action, _nx_achievements_action
    _last_visual_sig = None
    _bottom_dirty = True
    if _nx_settings_action:
        _nx_settings_action.setText(_tr("Anki Nexus — Paramètres"))
    if _nx_achievements_action:
        _nx_achievements_action.setText(_tr("Anki Nexus — Succès"))


def _get_bg_data_url(path: str) -> str:
    """Return a base64 data URL for the image at *path*, cached by path+mtime.
    Required because Qt WebEngine blocks file:// URLs inside stdHtml() content.
    Accepts paths starting with ~, with surrounding quotes, with spaces.
    """
    if not path:
        return ""
    try:
        path = path.strip().strip('"').strip("'")
        path = os.path.expanduser(path)
        p = Path(path)
        if not p.exists() or not p.is_file():
            return ""
        mtime = p.stat().st_mtime
        size = p.stat().st_size
        if size > 12 * 1024 * 1024:
            return ""
        cached = _bg_url_cache.get(path)
        if cached and cached.get("mtime") == mtime and cached.get("data_url"):
            return cached["data_url"]
        mime = mimetypes.guess_type(path)[0] or "image/png"
        with open(p, "rb") as f:
            data = base64.b64encode(f.read()).decode("ascii")
        url = f"data:{mime};base64,{data}"
        _bg_url_cache[path] = {"mtime": mtime, "data_url": url}
        return url
    except Exception:
        return ""


_icon_url_cache: dict = {}

def _get_icon_data_url(theme: str, btn_key: str, active_theme: str = None) -> str:
    """Return a base64 data URL for a theme-specific button icon if it exists, cached by path + mtime + color."""
    global _icon_url_cache
    try:
        cfg = _get_config()
        if not active_theme:
            active_theme = cfg.get("theme", "cyberpunk")
            
        text_color = "#ffffff"
        if active_theme in THEMES:
            text_color = THEMES[active_theme].get("text", "#ffffff")
            
        if theme == "default":
            names = [f"{btn_key}.svg", f"{btn_key}.png"]
            if btn_key == "create":
                names.extend(["new_deck.svg", "new_deck.png"])
            elif btn_key == "achievements":
                names.extend(["achievments.svg", "achievments.png"])
        else:
            names = [f"{btn_key}.png"]
            if btn_key == "create":
                names.append("new_deck.png")
            elif btn_key == "achievements":
                names.append("achievments.png")
                
        for name in names:
            p = ADDON_DIR / "icons" / theme / name
            if p.exists() and p.is_file():
                mtime = p.stat().st_mtime
                is_svg = p.suffix.lower() == ".svg"
                
                cache_key = (str(p), mtime, text_color if is_svg else "")
                if cache_key in _icon_url_cache:
                    return _icon_url_cache[cache_key]
                
                if is_svg:
                    with open(p, "r", encoding="utf-8") as f:
                        svg_content = f.read()
                    svg_content = svg_content.replace("#000000", text_color).replace("#000000".upper(), text_color).replace("#000", text_color)
                    data = base64.b64encode(svg_content.encode("utf-8")).decode("ascii")
                    url = f"data:image/svg+xml;base64,{data}"
                else:
                    mime = mimetypes.guess_type(str(p))[0] or "image/png"
                    with open(p, "rb") as f:
                        data = base64.b64encode(f.read()).decode("ascii")
                    url = f"data:{mime};base64,{data}"
                    
                _icon_url_cache[cache_key] = url
                return url
    except Exception:
        pass
    return ""


def _get_button_html(btn_key: str, default_emoji: str, text: str, extra_classes: str, onclick: str, title: str = "", cfg: dict = None) -> str:
    if cfg is None:
        cfg = {}
        
    theme = cfg.get("theme", "cyberpunk")
    icon_data_url = ""
    if theme != "default":
        icon_data_url = _get_icon_data_url(theme, btn_key, active_theme=theme)
        
    if not icon_data_url:
        icon_data_url = _get_icon_data_url("default", btn_key, active_theme=theme)
        
    border_radius = cfg.get("icon_border_radius", 8)
    show_text = cfg.get("show_button_text", True)
    
    classes = f"tbtn {extra_classes}".strip()
    if not show_text or not text:
        classes += " icon-only"
        
    if icon_data_url:
        classes += " has-custom-icon"
        
    title_attr = f' title="{title or text}"' if (title or not show_text or not text) else ""
    
    if icon_data_url:
        icon_html = f'<img src="{icon_data_url}" class="btn-icon" style="border-radius: {border_radius}px;" alt="" />'
    else:
        icon_html = default_emoji
        
    if show_text and text:
        btn_content = f"{icon_html}{text}" if icon_html.startswith("<") else f"{icon_html} {text}"
    else:
        btn_content = icon_html
        
    return f'<a class="{classes}" href="#" onclick="{onclick};return false"{title_attr}>{btn_content}</a>'


def _tz_offset_seconds() -> int:
    try:
        return int(datetime.now().astimezone().utcoffset().total_seconds())
    except Exception:
        return 0


# ── Sound effects ─────────────────────────────────────────────────
# Plays WAV files from sounds/ via Anki's av_player (works across platforms).
_SOUNDS_DIR = ADDON_DIR / "sounds"

# Map each sound name to the category whose toggle controls it
_SOUND_CATEGORY = {
    "click": "sound_clicks", "click_1": "sound_clicks",
    "click_2": "sound_clicks", "click_3": "sound_clicks",
    "click_soft": "sound_clicks",
    "nav_side": "sound_nav",
    "home": "sound_nav",
    "achievement": "sound_success", "success": "sound_success",
    "level_up": "sound_success", "xp_fill": "sound_success",
    "coin": "sound_coin",
    "sync_done": "sound_sync",
    "popup_open": "sound_popup", "popup_close": "sound_popup",
}

# Cache temporary volume-adjusted copies so we don't regenerate them every call
_volume_cache_dir: Optional[Path] = None
_volume_cache: dict = {}  # (name, volume_pct) -> Path


def _get_volume_cache_dir() -> Path:
    """Return a writable scratch dir for volume-adjusted sound copies."""
    global _volume_cache_dir
    if _volume_cache_dir is None:
        import tempfile
        _volume_cache_dir = Path(tempfile.gettempdir()) / "anki_nexus_sounds"
        _volume_cache_dir.mkdir(parents=True, exist_ok=True)
    return _volume_cache_dir


def _prepare_volume_file(name: str, volume: float, theme: str = None) -> Optional[Path]:
    """Return a path to a volume-adjusted copy of the sound, cached.
    Falls back to the original on any failure (volume control then ignored).
    Volume is 0.0–1.0.
    """
    if not theme:
        cfg = _get_config()
        theme = cfg.get("theme", "cyberpunk")
    
    # 1. Try sounds/[theme]/[name].mp3 / .wav
    src = _SOUNDS_DIR / theme / f"{name}.mp3"
    if not src.exists():
        src = _SOUNDS_DIR / theme / f"{name}.wav"
    
    if not src.exists():
        # 2. Try sounds/default/[name].mp3 / .wav
        src = _SOUNDS_DIR / "default" / f"{name}.mp3"
        if not src.exists():
            src = _SOUNDS_DIR / "default" / f"{name}.wav"
            if not src.exists():
                # 3. Try legacy sounds/[name].mp3 / .wav
                src = _SOUNDS_DIR / f"{name}.mp3"
                if not src.exists():
                    src = _SOUNDS_DIR / f"{name}.wav"
                    if not src.exists():
                        if name == "home":
                            return _prepare_volume_file("nav_side", volume, theme=theme)
                        return None

    # MP3 volume control fallback (no standard library support for raw MP3 framing volume adjustment, play at full volume)
    if src.suffix.lower() == ".mp3":
        return src

    if volume >= 0.99:
        return src  # full volume: use original
    pct = max(0, min(100, int(volume * 100)))
    key = (name, pct, theme)
    cached = _volume_cache.get(key)
    if cached and cached.exists():
        return cached
    try:
        import wave, audioop
        cache_dir = _get_volume_cache_dir()
        dst = cache_dir / f"{theme}_{name}_{pct}.wav"
        if not dst.exists():
            with wave.open(str(src), "rb") as r:
                params = r.getparams()
                frames = r.readframes(r.getnframes())
            factor = max(0.0, min(1.0, volume))
            sample_width = params.sampwidth
            try:
                frames = audioop.mul(frames, sample_width, factor)
            except Exception:
                return src
            with wave.open(str(dst), "wb") as wf:
                wf.setparams(params)
                wf.writeframes(frames)
        _volume_cache[key] = dst
        return dst
    except Exception:
        return src


def _play_sound_raw(name: str, volume: float = 1.0, theme: str = None) -> None:
    """Play a sound file ignoring config (used by test buttons)."""
    try:
        target = _prepare_volume_file(name, volume, theme)
        if not target or not target.exists():
            return
        from aqt.sound import av_player
        try:
            av_player.play_file(str(target))
        except AttributeError:
            try:
                av_player.play(str(target))
            except Exception:
                pass
    except Exception:
        pass


def _play_sound(name: str) -> None:
    """Play sounds/<name>.wav asynchronously, respecting config toggles + volume.
    Silently no-ops if disabled or file is missing."""
    try:
        cfg = _get_config()
        if not cfg.get("sound_effects", True):
            return
        cat = _SOUND_CATEGORY.get(name)
        if cat and not cfg.get(cat, True):
            return
        volume = max(0, min(100, int(cfg.get("sound_volume", 70)))) / 100.0
        if volume <= 0.0:
            return
        theme = cfg.get("theme", "cyberpunk")
        _play_sound_raw(name, volume, theme=theme)
    except Exception:
        pass


def _sync_user_backgrounds(cfg: Optional[dict] = None) -> List[str]:
    """
    Copies user-selected background images from their absolute paths to the add-on's 
    local 'user_bg/' web-exported directory. Hashing absolute paths allows safe,
    cross-origin-compliant referencing inside the Qt WebEngine.
    Returns a list of synced file names.
    """
    if cfg is None:
        cfg = _get_config()
    
    # Gather paths from config
    bg_list = list(cfg.get("custom_backgrounds", []))
    legacy_bg = cfg.get("custom_background", "").strip()
    if legacy_bg and legacy_bg not in bg_list:
        bg_list.insert(0, legacy_bg)
    
    user_bg_dir = ADDON_DIR / "user_bg"
    user_bg_dir.mkdir(parents=True, exist_ok=True)
    
    copied_filenames = []
    
    for original_path_str in bg_list:
        if not original_path_str:
            continue
        if original_path_str.startswith(("http://", "https://")):
            continue
        
        # Handle possible file:// prefix
        clean_path = original_path_str
        if clean_path.startswith("file://"):
            clean_path = clean_path[7:]
        
        # Ensure path is absolute
        source_path = Path(clean_path).absolute()
        if not source_path.exists() or not source_path.is_file():
            # If the original file does not exist, let's see if we already have it in user_bg
            # We can compute what its filename would be and see if it's there
            path_hash = hashlib.md5(str(source_path).encode("utf-8")).hexdigest()
            ext = source_path.suffix.lower()
            dest_name = f"{path_hash}{ext}"
            dest_path = user_bg_dir / dest_name
            if dest_path.exists():
                copied_filenames.append(dest_name)
            continue
        
        # Generate unique, stable filename based on path hash
        path_hash = hashlib.md5(str(source_path).encode("utf-8")).hexdigest()
        ext = source_path.suffix.lower()
        dest_name = f"{path_hash}{ext}"
        dest_path = user_bg_dir / dest_name
        
        try:
            # Only copy if file doesn't exist or size differs
            if not dest_path.exists() or dest_path.stat().st_size != source_path.stat().st_size:
                shutil.copy2(source_path, dest_path)
            copied_filenames.append(dest_name)
        except Exception:
            # Fallback if copying fails (e.g., permission issues)
            if dest_path.exists():
                copied_filenames.append(dest_name)
     
    # Cleanup obsolete files in user_bg/ that are not in copied_filenames
    try:
        for f in user_bg_dir.iterdir():
            if f.is_file() and f.name not in copied_filenames:
                f.unlink()
    except Exception:
        pass
         
    return copied_filenames


def _get_config() -> dict:
    cfg = mw.addonManager.getConfig(__name__)
    return cfg or {}


def _calc_level(total_xp: int) -> int:
    level, xp_needed, remaining = 1, LEVEL_XP_BASE, total_xp
    while remaining >= xp_needed:
        remaining -= xp_needed
        level += 1
        xp_needed = int(xp_needed * LEVEL_XP_GROWTH)
    return level


def _level_progress(total_xp: int) -> Tuple[int, int, int]:
    level, xp_needed, remaining = 1, LEVEL_XP_BASE, total_xp
    while remaining >= xp_needed:
        remaining -= xp_needed
        level += 1
        xp_needed = int(xp_needed * LEVEL_XP_GROWTH)
    return level, remaining, xp_needed


def _get_title(level: int) -> str:
    title = TITLES[0][1]
    for min_lvl, t in TITLES:
        if level >= min_lvl:
            title = t
    return _tr(title)


def _deck_emoji(name: str) -> str:
    n = name.lower()
    if any(w in n for w in ["japan", "kanji", "kana", "hiragana", "katakana"]): return "🇯🇵"
    if any(w in n for w in ["chinois", "mandarin", "chinese"]): return "🇨🇳"
    if any(w in n for w in ["espagnol", "spanish", "español"]): return "🇪🇸"
    if any(w in n for w in ["anglais", "english"]): return "🇬🇧"
    if any(w in n for w in ["allemand", "german", "deutsch"]): return "🇩🇪"
    if any(w in n for w in ["français", "french", "france"]): return "🇫🇷"
    if any(w in n for w in ["italien", "italian"]): return "🇮🇹"
    if any(w in n for w in ["russe", "russian"]): return "🇷🇺"
    if any(w in n for w in ["arabe", "arabic"]): return "🕌"
    if any(w in n for w in ["coréen", "korean", "hangul"]): return "🇰🇷"
    if any(w in n for w in ["math", "calcul", "algèbre", "géom", "statist", "algebra"]): return "📐"
    if any(w in n for w in ["bio", "biolog", "anatomie", "physiol"]): return "🔬"
    if any(w in n for w in ["chimie", "chemi", "molécule"]): return "⚗️"
    if any(w in n for w in ["physique", "physics", "mécanique"]): return "⚛️"
    if any(w in n for w in ["histoir", "history", "historic"]): return "🏛️"
    if any(w in n for w in ["music", "musique", "piano", "guitare", "theory"]): return "🎵"
    if any(w in n for w in ["code", "program", "python", "java", "script", "web", "dev"]): return "💻"
    if any(w in n for w in ["médecin", "medic", "pharmac", "santé", "health"]): return "⚕️"
    if any(w in n for w in ["droit", "law", "juridique", "legal"]): return "⚖️"
    if any(w in n for w in ["art", "dessin", "peinture", "draw"]): return "🎨"
    if any(w in n for w in ["géo", "géograph", "carte", "pays", "world"]): return "🌍"
    if any(w in n for w in ["litté", "poésie", "roman", "livre", "book", "read"]): return "📖"
    if any(w in n for w in ["philo", "philos"]): return "🤔"
    if any(w in n for w in ["sport", "foot", "tennis", "basket", "rugby"]): return "⚽"
    idx = sum(ord(c) for c in name) % len(DECK_EMOJIS)
    return DECK_EMOJIS[idx]


def _svg_ring(progress: float, size: int = 58, stroke: int = 5, color: str = "#6C5CE7") -> str:
    r = (size - stroke * 2) / 2
    circ = 2 * math.pi * r
    offset = circ * (1 - min(1.0, max(0.0, progress)))
    cx = cy = size / 2
    pct = int(progress * 100)
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}" style="transform:rotate(-90deg)">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="rgba(128,128,128,0.15)" stroke-width="{stroke}"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{color}" stroke-width="{stroke}"'
        f' stroke-dasharray="{circ:.1f}" stroke-dashoffset="{offset:.1f}" stroke-linecap="round"'
        f' style="transition:stroke-dashoffset 1s ease"/>'
        f'</svg>'
    )


def _get_deck_stats() -> dict:
    result = {}
    if not mw.col:
        return result
    try:
        tree = mw.col.sched.deck_due_tree()
        def traverse(node, prefix=""):
            full = (prefix + "::" + node.name) if prefix else node.name
            result[node.deck_id] = {
                "new": node.new_count, "learn": node.learn_count,
                "due": node.review_count, "name": full,
            }
            for child in node.children:
                traverse(child, full)
        for child in tree.children:
            traverse(child)
    except Exception:
        try:
            rows = mw.col.db.all("SELECT id, name FROM decks")
            for did, name in rows:
                result[did] = {"new": 0, "learn": 0, "due": 0, "name": name}
        except Exception:
            pass
    return result


def _build_deck_tree(stats_map: dict, deck_list: list) -> list:
    """Build hierarchical tree. Returns list of root nodes only."""
    node_map = {}
    roots = []
    for did, full_name in sorted(deck_list, key=lambda x: x[1]):
        parts = full_name.split("::")
        stats = stats_map.get(did, {"new": 0, "learn": 0, "due": 0})
        node = {
            "id": did, "full_name": full_name, "short": parts[-1],
            "stats": {"new": stats["new"], "learn": stats["learn"], "due": stats["due"]},
            "children": [],
        }
        node_map[full_name] = node
        parent_name = "::".join(parts[:-1])
        if parent_name and parent_name in node_map:
            node_map[parent_name]["children"].append(node)
        else:
            roots.append(node)
    return roots


def _agg_stats(node: dict) -> dict:
    """Sum stats of node + all descendants recursively."""
    tot = {"new": node["stats"]["new"], "learn": node["stats"]["learn"], "due": node["stats"]["due"]}
    for c in node["children"]:
        cs = _agg_stats(c)
        tot["new"] += cs["new"]
        tot["learn"] += cs["learn"]
        tot["due"] += cs["due"]
    return tot


def _count_descendants(node: dict) -> int:
    return sum(1 + _count_descendants(c) for c in node["children"])


def _get_tree_data(cfg: dict) -> list:
    """Build deck tree as a Python list of dicts. Roots only, subdecks nested.
    Cached for _CACHE_TTL_SECONDS — drill-down doesn't change deck stats.
    """
    if not mw.col:
        return []
    now = _nx_time.time()
    cached = _render_cache["tree_data"]
    if cached is not None and (now - _render_cache["tree_data_ts"]) < _CACHE_TTL_SECONDS:
        return cached
    result = _compute_tree_data(cfg)
    _render_cache["tree_data"] = result
    _render_cache["tree_data_ts"] = now
    return result


def _compute_tree_data(cfg: dict) -> list:
    """Heavy computation: walks the deck tree via the scheduler."""
    if not mw.col:
        return []
    # METHOD 1 (primary): deck_due_tree() — same as native UI
    try:
        tree = mw.col.sched.deck_due_tree()

        def convert(node, prefix=""):
            full = (prefix + "::" + node.name) if prefix else node.name
            return {
                "id": int(node.deck_id),
                "short": str(node.name),
                "full": full,
                "emoji": _deck_emoji(node.name),
                "due": int(node.review_count),
                "learn": int(node.learn_count),
                "new": int(node.new_count),
                "children": [convert(c, full) for c in node.children],
            }

        def aggregate(d):
            for c in d["children"]:
                aggregate(c)
                d["due"] += c["due"]
                d["learn"] += c["learn"]
                d["new"] += c["new"]

        roots = []
        for child in tree.children:
            d = convert(child)
            aggregate(d)
            roots.append(d)

        if roots:
            return roots
    except Exception:
        pass

    # METHOD 2 (fallback): name list + stats map
    stats_map = _get_deck_stats()
    deck_list = []
    try:
        raw_decks = mw.col.decks.all_names_and_ids()
        deck_list = [(d.id, d.name) for d in raw_decks]
    except Exception:
        pass
    if not deck_list:
        try:
            raw_decks = mw.col.decks.all()
            deck_list = [(d["id"], d["name"]) for d in raw_decks]
        except Exception:
            pass
    if not deck_list:
        try:
            rows = mw.col.db.all("SELECT id, name FROM decks WHERE name != 'Default'")
            deck_list = [(int(did), name) for did, name in rows]
        except Exception:
            return []

    if not deck_list:
        return []

    roots = _build_deck_tree(stats_map, deck_list)

    def node_to_dict(node: dict) -> dict:
        st = _agg_stats(node)
        return {
            "id": node["id"],
            "short": node["short"],
            "full": node["full_name"],
            "emoji": _deck_emoji(node["short"]),
            "due": st["due"],
            "learn": st["learn"],
            "new": st["new"],
            "children": [node_to_dict(c) for c in node["children"]],
        }

    return [node_to_dict(r) for r in roots]


def _get_deck_logical_progress(deck_id: int, deck_full_name: str, active_due: int, active_learn: int, active_new: int) -> float:
    """Calculate progress logically:
    - 0% if no cards have been discovered yet.
    - 100% if all cards are discovered and there are 0 active cards today.
    - In between, progress is: (discovered_cards - 0.5 * (active_due + active_learn)) / total_cards.
    """
    if not mw.col:
        return 1.0 if (active_due + active_learn + active_new) == 0 else 0.0
    try:
        # Get all subdeck IDs
        dids = [deck_id]
        prefix = deck_full_name + "::"
        for d in mw.col.decks.all_names_and_ids():
            if d.name.startswith(prefix):
                dids.append(d.id)
                
        # Get total cards and new cards in DB using 'type = 0' for accurate new status
        placeholders = ",".join("?" for _ in dids)
        query = f"SELECT COUNT(*), SUM(CASE WHEN type = 0 THEN 1 ELSE 0 END) FROM cards WHERE did IN ({placeholders})"
        row = mw.col.db.first(query, *dids)
        if row:
            total_cards = row[0] or 0
            new_cards = row[1] or 0
            
            if total_cards == 0:
                return 1.0
                
            discovered = max(0, total_cards - new_cards)
            if discovered == 0:
                return 0.0
                
            # If all cards are studied (no new cards left) and no cards are due/learn today
            active_today = active_due + active_learn + active_new
            if new_cards == 0 and active_today == 0:
                return 1.0
                
            # Calculate logical progress based on weights:
            # - undiscovered/new cards (new_cards) get 0.0
            # - active due/learn cards (active_due + active_learn) get 0.5 (discovered but active today)
            # - clean/retained cards get 1.0
            active_today_discovered = min(discovered, active_due + active_learn)
            clean_discovered = discovered - active_today_discovered
            
            progress = (clean_discovered * 1.0 + active_today_discovered * 0.5) / total_cards
            return max(0.0, min(1.0, progress))
    except Exception:
        pass
        
    # Fallback to standard dynamic curve
    total = active_due + active_learn + active_new
    if total == 0:
        return 1.0
    return max(0.0, 1.0 - total / (total + 10))


def _render_deck_card(node: dict, cfg: dict) -> str:
    """Render a single deck card as static HTML (Python-side, no JS dependency)."""
    total = node["due"] + node["learn"] + node["new"]
    is_zero = total == 0
    has_kids = len(node["children"]) > 0
    show_rings = cfg.get("show_progress_rings", True)
    show_due = cfg.get("show_due_counts", True)
    compact = cfg.get("compact_mode", False)

    full_esc = node["full"].replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')
    short_esc = node["short"].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

    icon_p = _get_custom_deck_icon_path(node["id"])
    icon_html = ""
    if icon_p:
        data_url = _get_bg_data_url(str(icon_p))
        if data_url:
            icon_html = f'<img src="{data_url}" class="dc-custom-icon" />'

    # Click handling: all navigation is server-side via pycmd. No JS magic.
    # - card with subdecks: click anywhere on card → open subdecks (Python re-renders)
    # - card without subdecks: click → study
    # - "Tout réviser" button on folder cards → study deck + all subdecks
    click_act = f"pycmd('nx:open:{node['id']}')" if has_kids else f"pycmd('nx:study:{node['id']}')"
    study_act = f"event.stopPropagation();pycmd('nx:study:{node['id']}')"
    title_extra = f' — {_tr("Cliquez pour ouvrir les sous-decks")}' if has_kids else ""

    if has_kids:
        study_lbl = f"▶ {_tr('Tout réviser')} ({total})" if total > 0 else f"✓ {_tr('À jour')}"
    else:
        study_lbl = f"▶ {_tr('Réviser')} ({total})" if total > 0 else f"✓ {_tr('À jour')}"

    progress = _get_deck_logical_progress(node["id"], node["full"], node["due"], node["learn"], node["new"])

    # Dynamic red-to-green HSL color based on progress (0% = red (0), 100% = green (120))
    hue = int(progress * 120)
    ring_col = f"hsl({hue}, 85%, 52%)"

    ring_html = ""
    if show_rings:
        if compact:
            sz, sw = 38, 4
            fs = 8
        else:
            sz, sw = 52, 5
            fs = 11
        r = (sz - sw * 2) / 2
        c = 2 * math.pi * r
        off = c * (1 - min(1, max(0, progress)))
        cx = sz / 2
        ring_html = (
            f'<div class="dc-ring" style="width:{sz}px; height:{sz}px; position:relative;"><svg width="{sz}" height="{sz}" viewBox="0 0 {sz} {sz}" '
            f'style="display:block;">'
            f'<g transform="rotate(-90 {cx} {cx})">'
            f'<circle cx="{cx}" cy="{cx}" r="{r:.1f}" fill="none" stroke="rgba(128,128,128,0.15)" stroke-width="{sw}"/>'
            f'<circle cx="{cx}" cy="{cx}" r="{r:.1f}" fill="none" stroke="{ring_col}" stroke-width="{sw}" '
            f'stroke-dasharray="{c:.1f}" stroke-dashoffset="{off:.1f}" stroke-linecap="round"/>'
            f'</g>'
            f'<text x="{cx}" y="{cx}" dominant-baseline="central" text-anchor="middle" '
            f'style="font-family:system-ui, -apple-system, sans-serif; font-weight:800; font-size:{fs}px; fill:var(--tx); opacity:0.9;">'
            f'{int(progress * 100)}%'
            f'</text>'
            f'</svg></div>'
        )

    stats_html = ""
    if show_due:
        stats_html = (
            f'<div class="dc-stats">'
            f'<div class="sp"><span class="sp-v due">{node["due"]}</span><span class="sp-l">{_tr("Dues")}</span></div>'
            f'<div class="sp"><span class="sp-v lrn">{node["learn"]}</span><span class="sp-l">{_tr("App.")}</span></div>'
            f'<div class="sp"><span class="sp-v nw">{node["new"]}</span><span class="sp-l">{_tr("Nv.")}</span></div>'
            f'</div>'
        )

    badge_html = ""
    if has_kids:
        n = len(node["children"])
        sub_label = _tr("sous-decks") if n > 1 else _tr("sous-deck")
        badge_html = (
            f'<div class="dc-ch-badge">{n} {sub_label} ›</div>'
        )

    folder_class = " has-kids" if has_kids else ""

    if has_kids:
        action_buttons = f'<button class="study-btn-folder" onclick="{study_act}">{study_lbl}</button>'
    else:
        action_buttons = f'<button class="study-btn" onclick="{study_act}">{study_lbl}</button>'

    return (
        f'<div class="dc{folder_class}{" zero" if is_zero else ""}" '
        f'onclick="{click_act}" oncontextmenu="event.preventDefault();pycmd(\'nx:menu:{node["id"]}\');return false" '
        f'title="{full_esc}{title_extra}">'
        f'<div class="dc-head"><div style="flex:1; min-width:0;">'
        f'<div class="dc-name">{icon_html}{short_esc}</div>{badge_html}</div>{ring_html}</div>'
        f'{stats_html}'
        f'<div class="dc-bar"><div class="dc-bar-fill" style="width:{int(progress*100)}%"></div></div>'
        f'{action_buttons}'
        f'</div>'
    )


def _render_breadcrumb(trail: list) -> str:
    """Render breadcrumb HTML. Empty if at root."""
    if not trail:
        return ""
    parts = [f'<button class="bc-btn" onclick="pycmd(\'nx:home\')">🏠 {_tr("Paquets")}</button>']
    for i, lvl in enumerate(trail):
        parts.append('<span class="bc-sep">›</span>')
        short_esc = lvl["short"].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        if i < len(trail) - 1:
            parts.append(
                f'<button class="bc-btn" onclick="pycmd(\'nx:goto:{i+1}\')">{short_esc}</button>'
            )
        else:
            parts.append(f'<span class="bc-current">{short_esc}</span>')
    parts.append(f'<button class="bc-btn bc-back" onclick="pycmd(\'nx:back\')">← {_tr("Retour")}</button>')
    return "".join(parts)


def _get_anki_rollover_hour() -> int:
    """Anki's daily cutoff in hours (default 4am). Matches Review Heatmap behavior."""
    try:
        sched = mw.col.sched
        v = 1
        try:
            if mw.col.v3_scheduler():
                v = 3
        except AttributeError:
            try:
                v = mw.col.sched_ver()
            except AttributeError:
                try:
                    v = mw.col.schedVer()
                except AttributeError:
                    v = 1
        if v >= 2:
            return int(mw.col.conf.get("rollover", 4))
        start = datetime.fromtimestamp(mw.col.crt)
        return start.hour
    except Exception:
        return 4


def _get_review_history() -> Dict[str, int]:
    """Return dict {date_iso: review_count} for the last N days.
    Uses Anki's day-cutoff rollover (default 4am) for correct day buckets,
    matching how the native stats screen and Review Heatmap count days.
    """
    now = _nx_time.time()
    cfg = _get_config()
    cached = _render_cache["review_history"]
    if cached is not None and (now - _render_cache["review_history_ts"]) < _HEATMAP_TTL_SECONDS:
        return cached

    out: Dict[str, int] = {}
    if not mw.col:
        return out
    try:
        days_back = int(cfg.get("heatmap_history_days", 365))
        cutoff_ms = int((datetime.now() - timedelta(days=days_back)).timestamp() * 1000)
        # Apply Anki rollover offset so days align with Anki's own day boundaries
        rollover_s = _get_anki_rollover_hour() * 3600
        # WHERE ease > 0 ignores rescheduled / cramming entries (ease=0)
        rows = mw.col.db.all(
            "SELECT CAST(STRFTIME('%s', id/1000 - ?, 'unixepoch', 'localtime', "
            "'start of day') AS INTEGER) AS day, COUNT(*) "
            "FROM revlog WHERE id >= ? AND ease > 0 GROUP BY day ORDER BY day",
            rollover_s, cutoff_ms,
        )
        for (day_ts, cnt) in rows:
            try:
                day = datetime.fromtimestamp(int(day_ts)).date().isoformat()
                out[day] = out.get(day, 0) + int(cnt)
            except Exception:
                continue
    except Exception:
        pass

    _render_cache["review_history"] = out
    _render_cache["review_history_ts"] = now
    return out


def _get_review_forecast() -> Dict[str, int]:
    """Return dict {date_iso: forecast_count} for the next N days.
    Reads `cards` table for queue 2 (review) and 3 (day-learn) cards.
    Matches Review Heatmap's _cards_due query.
    """
    out: Dict[str, int] = {}
    if not mw.col:
        return out
    try:
        cfg = _get_config()
        forecast_days = int(cfg.get("heatmap_forecast_days", 90))
        if forecast_days <= 0:
            return out
        sched_today = mw.col.sched.today
        rollover = _get_anki_rollover_hour()
        # `due - sched_today` = relative days from today (0=today, 1=tomorrow…)
        rows = mw.col.db.all(
            f"SELECT STRFTIME('%s', 'now', '-{rollover} hours', 'localtime', "
            f"'start of day') + (due - ?) * 86400 AS day, COUNT(*) "
            f"FROM cards WHERE queue IN (2,3) AND (due - ?) BETWEEN 0 AND ? "
            f"GROUP BY day ORDER BY day",
            sched_today, sched_today, forecast_days,
        )
        for (day_ts, cnt) in rows:
            try:
                day = datetime.fromtimestamp(int(day_ts)).date().isoformat()
                out[day] = out.get(day, 0) + int(cnt)
            except Exception:
                continue
    except Exception:
        pass
    return out


def _compute_heatmap_stats(history: Dict[str, int]) -> dict:
    """Compute streak stats from a review history dict.
    Returns: {streak_max, streak_cur, days_active, pct_days, avg_per_active_day, total}.
    Mirrors the calculation done by Review Heatmap.
    """
    if not history:
        return {"streak_max": 0, "streak_cur": 0, "days_active": 0,
                "pct_days": 0, "avg_per_active_day": 0, "total": 0}

    # Sort by date ascending
    days = sorted(history.keys())
    first_day = date.fromisoformat(days[0])
    today = date.today()
    total = sum(history.values())
    days_active = len(days)

    # Walk through to compute streaks
    streak_max = 0
    streak_cur = 0
    cur = 0
    prev: Optional[date] = None
    for d_iso in days:
        d = date.fromisoformat(d_iso)
        if prev is None or (d - prev).days == 1:
            cur += 1
        else:
            streak_max = max(streak_max, cur)
            cur = 1
        prev = d
    streak_max = max(streak_max, cur)

    # Current streak: only count if last activity was today or yesterday
    last_d = date.fromisoformat(days[-1])
    if (today - last_d).days <= 1:
        streak_cur = cur

    days_total = max(1, (today - first_day).days + 1)
    pct_days = int(round(days_active / days_total * 100)) if days_total > 0 else 0
    avg = int(round(total / max(1, days_active)))

    return {
        "streak_max": streak_max,
        "streak_cur": streak_cur,
        "days_active": days_active,
        "pct_days": pct_days,
        "avg_per_active_day": avg,
        "total": total,
    }


def _render_heatmap(cfg: dict, theme: dict) -> str:
    """Render a GitHub-style activity heatmap with stats and forecast.
    Native re-implementation of Review Heatmap's core features:
      - past activity from revlog (with Anki rollover-aware day buckets)
      - forecast of upcoming due cards (queue 2,3) on the right
      - statistics: current streak, best streak, % days active, daily average
    """
    if not cfg.get("show_heatmap", True):
        return ""
    history = _get_review_history()
    forecast = _get_review_forecast() if cfg.get("heatmap_forecast", True) else {}
    if not history and not forecast:
        return ""

    stats = _compute_heatmap_stats(history)
    today = date.today()
    today_count = history.get(today.isoformat(), 0)

    # Date window: from `days_back` ago to `forecast_days` from now
    days_back = max(30, int(cfg.get("heatmap_history_days", 365)))
    forecast_days = max(0, int(cfg.get("heatmap_forecast_days", 90))) if cfg.get("heatmap_forecast", True) else 0
    start = today - timedelta(days=min(days_back, 730))
    end = today + timedelta(days=forecast_days)
    # Align start to Monday
    while start.weekday() != 0:
        start -= timedelta(days=1)

    # Intensity bucketing: use the 95th percentile to avoid one outlier flattening
    # the whole scale (matches Review Heatmap's behavior).
    values = sorted(history.values())
    if values:
        p95 = values[int(len(values) * 0.95)] if len(values) > 1 else values[-1]
        max_v = max(p95, 1)
    else:
        max_v = 1

    def level_for(v: int) -> int:
        if v <= 0:
            return 0
        ratio = v / max_v
        if ratio < 0.20: return 1
        if ratio < 0.40: return 2
        if ratio < 0.60: return 3
        if ratio < 0.85: return 4
        return 5

    fc_values = sorted(forecast.values()) if forecast else []
    if fc_values:
        fc_p95 = fc_values[int(len(fc_values) * 0.95)] if len(fc_values) > 1 else fc_values[-1]
        fc_max = max(fc_p95, 1)
    else:
        fc_max = 1

    def fc_level_for(v: int) -> int:
        if v <= 0:
            return 0
        ratio = v / fc_max
        if ratio < 0.20: return 1
        if ratio < 0.40: return 2
        if ratio < 0.60: return 3
        if ratio < 0.85: return 4
        return 5

    # Build cells week by week
    cur = start
    weeks = []
    while cur <= end:
        week_col = []
        for _ in range(7):
            iso = cur.isoformat()
            if cur > end or cur < start:
                week_col.append(None)
            elif cur > today:
                v = forecast.get(iso, 0)
                lvl = fc_level_for(v)
                tip = f"{cur.strftime('%d %b %Y')} — {v} {_tr('cartes prévues')}" if v else cur.strftime('%d %b %Y')
                week_col.append(('fc', iso, v, lvl, tip))
            else:
                v = history.get(iso, 0)
                lvl = level_for(v)
                tip = f"{cur.strftime('%d %b %Y')} — {v} {_tr('révisions')}" if v else cur.strftime('%d %b %Y')
                week_col.append(('hist', iso, v, lvl, tip))
            cur += timedelta(days=1)
        weeks.append(week_col)

    # Render as SVG grid
    svg_w = len(weeks) * 13 + 30
    svg_h = 7 * 13 + 20
    svg_parts = [f'<svg width="100%" height="{svg_h}" viewBox="0 0 {svg_w} {svg_h}" style="overflow:visible">']

    # Month labels
    month_labels = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]
    if cfg.get("language", "fr") == "en":
        month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    last_month = -1
    for wi in range(len(weeks)):
        day0 = start + timedelta(days=wi * 7)
        if day0.month != last_month and day0.day <= 7:
            x = wi * 13 + 30
            svg_parts.append(
                f'<text x="{x}" y="10" fill="currentColor" opacity=".55" font-size="9">'
                f'{month_labels[day0.month - 1]}</text>'
            )
            last_month = day0.month

    # Weekday labels
    wd_labels = ["L", "M", "M", "J", "V", "S", "D"] if cfg.get("language", "fr") == "fr" else ["M", "T", "W", "T", "F", "S", "S"]
    for di in [0, 2, 4, 6]:
        y = di * 13 + 22
        svg_parts.append(
            f'<text x="0" y="{y}" fill="currentColor" opacity=".5" font-size="9">{wd_labels[di]}</text>'
        )

    # Cells
    # Pre-localize the date format pieces to avoid passing them per-cell
    review_word = _tr("révisions")
    fc_word = _tr("cartes prévues")
    for wi, week in enumerate(weeks):
        x = wi * 13 + 30
        for di, cell in enumerate(week):
            if cell is None:
                continue
            kind, iso, v, lvl, _tip = cell
            y = di * 13 + 14
            cls_kind = "hm-fc" if kind == "fc" else "hm-hist"
            label = fc_word if kind == "fc" else review_word
            svg_parts.append(
                f'<rect class="hm-cell {cls_kind} hm-l{lvl}" '
                f'data-d="{iso}" data-v="{v}" data-k="{kind}" data-l="{label}" '
                f'x="{x}" y="{y}" width="11" height="11" rx="2"></rect>'
            )

    # Mark "today" with an outline ring
    today_idx = (today - start).days
    today_wi = today_idx // 7
    today_di = today_idx % 7
    if 0 <= today_wi < len(weeks):
        tx = today_wi * 13 + 30
        ty = today_di * 13 + 14
        svg_parts.append(
            f'<rect x="{tx-1}" y="{ty-1}" width="13" height="13" rx="3" '
            f'fill="none" stroke="currentColor" stroke-width="1" opacity="0.7"/>'
        )

    svg_parts.append('</svg>')

    activity_lbl = _tr("Activité de révision")
    return (
        f'<div id="heatmap" style="margin-top:14px">'
        f'<div class="panel">'
        f'<div class="panel-ttl" style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px">'
        f'<span>🔥 {activity_lbl}</span>'
        f'<span style="font-size:11px;opacity:.7;font-weight:600">{stats["total"]:,} {_tr("révisions au total")}</span>'
        f'</div>'
        # Stat row
        f'<div class="hm-stats">'
        f'<div class="hm-stat"><div class="hm-stat-v">🔥 {stats["streak_cur"]}</div>'
        f'<div class="hm-stat-l">{_tr("Série actuelle")}</div></div>'
        f'<div class="hm-stat"><div class="hm-stat-v">🏆 {stats["streak_max"]}</div>'
        f'<div class="hm-stat-l">{_tr("Meilleure série")}</div></div>'
        f'<div class="hm-stat"><div class="hm-stat-v">{stats["pct_days"]}%</div>'
        f'<div class="hm-stat-l">{_tr("Jours actifs")}</div></div>'
        f'<div class="hm-stat"><div class="hm-stat-v">{stats["avg_per_active_day"]}</div>'
        f'<div class="hm-stat-l">{_tr("Moyenne / jour")}</div></div>'
        f'<div class="hm-stat"><div class="hm-stat-v">{today_count}</div>'
        f'<div class="hm-stat-l">{_tr("Aujourd hui")}</div></div>'
        f'</div>'
        f'<div style="overflow-x:auto;color:var(--tx);padding:6px 0 2px">{"".join(svg_parts)}</div>'
        # Legend with both past and forecast scales
        f'<div class="hm-legend">'
        f'<span class="hm-legend-l">{_tr("Passé")}</span>'
        f'<span class="hm-cell hm-hist hm-l0 hm-swatch"></span>'
        f'<span class="hm-cell hm-hist hm-l1 hm-swatch"></span>'
        f'<span class="hm-cell hm-hist hm-l2 hm-swatch"></span>'
        f'<span class="hm-cell hm-hist hm-l3 hm-swatch"></span>'
        f'<span class="hm-cell hm-hist hm-l4 hm-swatch"></span>'
        f'<span class="hm-cell hm-hist hm-l5 hm-swatch"></span>'
        + (
            f'<span style="margin-left:14px" class="hm-legend-l">{_tr("À venir")}</span>'
            f'<span class="hm-cell hm-fc hm-l1 hm-swatch"></span>'
            f'<span class="hm-cell hm-fc hm-l2 hm-swatch"></span>'
            f'<span class="hm-cell hm-fc hm-l3 hm-swatch"></span>'
            f'<span class="hm-cell hm-fc hm-l4 hm-swatch"></span>'
            f'<span class="hm-cell hm-fc hm-l5 hm-swatch"></span>'
            if cfg.get("heatmap_forecast", True) else ""
        ) +
        f'</div>'
        f'</div></div>'
    )


# ═══════════════════════════════════════════════════════════
# WIDGETS (Exam dates, Pomodoro, …) — themed, shown at bottom of home page
# ═══════════════════════════════════════════════════════════

def _render_exam_widget(cfg: dict, t: dict) -> str:
    """Show upcoming exam dates per deck with cards/day estimation."""
    if not cfg.get("show_exam_widget", True) or not gam_data:
        return ""
    exam_dates = gam_data.data.get("exam_dates", {})
    if not exam_dates:
        # Empty state — invite to set an exam
        hint = _tr("Faites un clic droit sur un paquet pour définir une date d examen.")
        return (
            f'<div class="nx-widget" id="wg-exam">'
            f'<div class="panel-ttl">📅 {_tr("Examens à venir")}</div>'
            f'<div style="padding:12px 0;color:var(--td);font-size:12px;text-align:center;font-style:italic">{hint}</div>'
            f'</div>'
        )
    today = date.today()
    rows = []
    for deck_id_str, info in exam_dates.items():
        try:
            exam_d = date.fromisoformat(info["date"])
        except Exception:
            continue
        days_left = (exam_d - today).days
        if days_left < 0:
            # Past exam — show but greyed
            rows.append({"id": deck_id_str, "info": info, "days": days_left, "exam_date": exam_d, "past": True})
            continue
        # Estimate cards/day: total cards in deck divided by days remaining
        try:
            did = int(deck_id_str)
            # Cards still to learn (new + due) within this deck and its descendants
            total_cards = _count_deck_remaining(did)
        except Exception:
            total_cards = 0
        per_day = max(1, total_cards // max(1, days_left)) if days_left > 0 else total_cards
        rows.append({"id": deck_id_str, "info": info, "days": days_left,
                     "exam_date": exam_d, "total": total_cards, "per_day": per_day, "past": False})

    rows.sort(key=lambda r: r["days"])
    items_html = []
    for r in rows:
        info = r["info"]
        label = info.get("label", "")
        deck_name = info.get("deck_name", "")
        exam_str = r["exam_date"].strftime("%d %b %Y")

        icon_p = _get_custom_deck_icon_path(int(r["id"]))
        icon_html = ""
        if icon_p:
            data_url = _get_bg_data_url(str(icon_p))
            if data_url:
                icon_html = f'<img src="{data_url}" class="dc-custom-icon" />'

        if r["past"]:
            badge = f'<span class="exam-badge past">{_tr("Terminé")}</span>'
            estimate = ""
        elif r["days"] == 0:
            badge = f'<span class="exam-badge today">📌 {_tr("Aujourd hui !")}</span>'
            estimate = f'<div class="exam-estimate">{r["total"]} {_tr("cartes restantes")}</div>'
        else:
            d_word = _tr("jours") if r["days"] > 1 else _tr("jour")
            badge = f'<span class="exam-badge">J-{r["days"]}</span>'
            estimate = (
                f'<div class="exam-estimate">{r["total"]} {_tr("cartes")} · '
                f'≈ <b>{r["per_day"]}/{_tr("jour")}</b> {_tr("pour tenir le rythme")}</div>'
            )
        items_html.append(
            f'<div class="exam-row" oncontextmenu="event.preventDefault();pycmd(\'nx:menu:{r["id"]}\');return false">'
            f'<div class="exam-row-left">'
            f'<div class="exam-name">{label}</div>'
            f'<div class="exam-deck">{icon_html}{deck_name}</div>'
            f'<div class="exam-date">{exam_str}</div>'
            f'</div>'
            f'<div class="exam-row-right">{badge}{estimate}</div>'
            f'</div>'
        )
    return (
        f'<div class="nx-widget" id="wg-exam">'
        f'<div class="panel-ttl">📅 {_tr("Examens à venir")}</div>'
        f'{"".join(items_html)}'
        f'</div>'
    )


def _count_deck_remaining(deck_id: int) -> int:
    """Estimate total cards remaining for a deck and its descendants (new + due)."""
    if not mw.col:
        return 0
    try:
        tree = mw.col.sched.deck_due_tree()
        def find(node):
            if int(getattr(node, "deck_id", 0)) == deck_id:
                return node
            for c in getattr(node, "children", []):
                r = find(c)
                if r is not None:
                    return r
            return None
        target = find(tree)
        if target is None:
            return 0
        def total(node):
            s = int(node.new_count) + int(node.review_count) + int(node.learn_count)
            for c in node.children:
                s += total(c)
            return s
        return total(target)
    except Exception:
        return 0


def _render_pomodoro_widget(cfg: dict, t: dict) -> str:
    """Pomodoro timer widget — deactivated in home page, moved to reviewer PyQt HUD."""
    return ""


def _render_initial_grid(roots: list, cfg: dict) -> str:
    """Render the grid HTML server-side so decks show even if JS hasn't run."""
    if not roots:
        empty = (
            f'<div style="grid-column:1/-1;text-align:center;padding:60px 20px;opacity:.6;">'
            f'<div style="font-size:3rem;margin-bottom:16px;">📭</div>'
            f'<div style="font-size:1.2rem;margin-bottom:8px;">{_tr("Aucun paquet trouvé")}</div>'
            f'<div style="font-size:.9rem;">{_tr("Créez votre premier paquet ci-dessous")}</div>'
            f'</div>'
        )
        cards = empty
    else:
        cards = "".join(_render_deck_card(r, cfg) for r in roots)
    add_btn = (
        f'<div class="add-dc" onclick="pycmd(\'nx:create\')">'
        f'<span class="add-icon">➕</span><span>{_tr("Nouveau Deck")}</span></div>'
    )
    return cards + add_btn


# ═══════════════════════════════════════════════════════════
# GÉNÉRATION HTML / CSS
# ═══════════════════════════════════════════════════════════

def _build_css(t: dict, cfg: dict) -> str:
    fs = {"small": "13px", "medium": "15px", "large": "17px"}.get(cfg.get("font_size", "medium"), "15px")
    br = {"rounded": "12px", "sharp": "4px", "pill": "20px"}.get(cfg.get("card_style", "rounded"), "12px")
    glow = t["glow"] if cfg.get("glow_effects", True) else "none"
    card_glow = t["card_glow"] if cfg.get("glow_effects", True) else f"0 0 0 2px {t['primary']}"
    spd = {"slow": "0.5s", "normal": "0.25s", "fast": "0.12s"}.get(cfg.get("animation_speed", "normal"), "0.25s")
    pat = cfg.get("background_pattern", "dots")
    bg_pat = ""
    if pat == "dots":
        bg_pat = "body::before{content:'';position:fixed;top:0;left:0;right:0;bottom:0;background-image:radial-gradient(circle,rgba(255,255,255,0.028) 1px,transparent 1px);background-size:28px 28px;pointer-events:none;z-index:0;}"
    elif pat == "grid":
        bg_pat = "body::before{content:'';position:fixed;top:0;left:0;right:0;bottom:0;background-image:linear-gradient(rgba(255,255,255,0.025) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,0.025) 1px,transparent 1px);background-size:40px 40px;pointer-events:none;z-index:0;}"

    # Custom background image: rendered via a <img> tag at the very back (see
    # _build_html), with the theme's decorative pseudos disabled so it actually
    # shows. We make panels translucent so the image is visible THROUGH the UI
    # — otherwise it would only show in page margins.
    bg_image_path = cfg.get("custom_background", "").strip()
    if bg_image_path and _get_bg_data_url(bg_image_path):
        visibility = max(0.0, min(1.0, cfg.get("background_opacity", 0.5)))
        blur = int(cfg.get("background_blur", 0))
        blur_css = f"filter: blur({blur}px) brightness(0.92) !important;" if blur > 0 else ""
        # Panel transparency tied to image visibility: more visible image → more transparent panels
        panel_alpha = round(1.0 - visibility * 0.4, 3)
        bg_pat = (
            # Kill theme decorative pseudo overlays — they would mask the image
            "body::before, body::after { content: none !important; "
            "display: none !important; background: none !important; }"
            # The actual image — a real <img> element, fixed behind everything
            "#nx-bg-img { "
            "position: fixed !important; top: 0 !important; left: 0 !important; "
            "width: 100vw !important; height: 100vh !important; "
            "object-fit: cover !important; object-position: center !important; "
            f"opacity: {visibility} !important; {blur_css}"
            "pointer-events: none !important; z-index: 0 !important; "
            "user-select: none; -webkit-user-drag: none; }"
            # Keep body bg colour as fallback under the image
            "body { background-attachment: fixed !important; }"
            # UI above the image
            "#app { position: relative !important; z-index: 2 !important; }"
            # Translucent panels so the image is visible through them
            "#hud, .panel, .dc, #toolbar, #goal-bar-wrap, #bc-wrap, .nx-widget { "
            f"background-color: color-mix(in srgb, var(--c1) {int(panel_alpha*100)}%, transparent) !important; "
            "backdrop-filter: blur(8px) saturate(120%) !important; "
            "-webkit-backdrop-filter: blur(8px) saturate(120%) !important; }"
        )

    return f"""
*{{box-sizing:border-box;margin:0;padding:0}}
:root{{
  --p:{t['primary']};--pl:{t['primary_light']};--s:{t['secondary']};--ac:{t['accent']};
  --dn:{t['danger']};--ok:{t['success']};
  --bg:{t['bg']};--c1:{t['bg_card']};--c2:{t['bg_card2']};
  --b:{t['border']};--tx:{t['text']};--td:{t['text_dim']};
  --xg:{t['xp_grad']};--gw:{glow};--cg:{card_glow};
  --r:{br};--fs:{fs};--sp:{spd};
}}
body{{background:var(--bg);color:var(--tx);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;font-size:var(--fs);min-height:100vh;overflow-x:hidden}}
{bg_pat}
#app{{position:relative;z-index:1;padding:18px 20px;max-width:1400px;margin:0 auto}}

/* ── HUD ── */
#hud{{background:var(--c1);border:1px solid var(--b);border-radius:var(--r);padding:14px 18px;margin-bottom:12px;display:flex;align-items:center;gap:16px;box-shadow:var(--gw)}}
#avatar-wrap{{display:flex;align-items:center;gap:10px;flex-shrink:0}}
#avatar{{width:48px;height:48px;background:linear-gradient(135deg,var(--p),var(--s));border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:22px;border:2px solid var(--pl);flex-shrink:0}}
#pinfo{{display:flex;flex-direction:column;gap:1px}}
#ptitle{{font-size:10px;color:var(--ac);text-transform:uppercase;letter-spacing:1.2px;font-weight:700}}
#pname{{font-size:15px;font-weight:800;color:var(--tx)}}
#lvl-section{{flex:1;min-width:180px}}
#lvl-header{{display:flex;justify-content:space-between;margin-bottom:5px;font-size:12px}}
#lvl-badge{{background:var(--p);color:#fff;padding:2px 9px;border-radius:20px;font-weight:800;font-size:12px}}
#xp-label{{color:var(--td)}}
#xp-bar{{height:8px;background:var(--c2);border-radius:4px;overflow:hidden;border:1px solid var(--b)}}
#xp-fill{{height:100%;background:var(--xg);border-radius:4px;width:0%;transition:width 0.5s cubic-bezier(.4,0,.2,1)}}
.hstat{{display:flex;flex-direction:column;align-items:center;gap:3px;padding:8px 14px;background:var(--c2);border-radius:var(--r);border:1px solid var(--b);flex-shrink:0;cursor:default;transition:all var(--sp)}}
.hstat:hover{{border-color:var(--p);box-shadow:var(--gw)}}
.hstat-icon{{font-size:18px}}
.hstat-val{{font-size:15px;font-weight:800}}
.hstat-lbl{{font-size:9px;color:var(--td);text-transform:uppercase;letter-spacing:.6px}}
.hstat.clickable{{cursor:pointer}}
.hstat-img{{width:20px;height:20px;object-fit:contain;vertical-align:middle}}
.avatar-img{{width:100%;height:100%;border-radius:inherit;object-fit:cover;display:block}}
.hstat-settings{{justify-content:center;align-self:stretch;padding:8px 16px}}

/* ── Daily Goal ── */
#goal-bar-wrap{{background:var(--c1);border:1px solid var(--b);border-radius:var(--r);padding:12px 18px;margin-bottom:12px;display:flex;align-items:center;gap:14px}}
#goal-lbl{{font-size:12px;font-weight:700;color:var(--td);white-space:nowrap}}
#goal-bar{{flex:1;height:10px;background:var(--c2);border-radius:5px;overflow:hidden;border:1px solid var(--b)}}
#goal-fill{{height:100%;border-radius:5px;background:linear-gradient(90deg,var(--s),var(--ac));transition:width 0.5s ease}}
#goal-txt{{font-size:13px;font-weight:800;white-space:nowrap}}

/* ── Toolbar ── */
#toolbar{{display:flex;gap:8px;margin-bottom:14px;align-items:center;flex-wrap:wrap}}
.tbtn{{padding:8px 15px;border-radius:var(--r);border:1px solid var(--b);background:var(--c1);color:var(--tx);cursor:pointer;font-size:12px;font-weight:700;transition:all var(--sp);text-decoration:none;display:inline-flex;align-items:center;gap:5px;user-select:none}}
.tbtn:hover{{background:var(--p);border-color:var(--p);color:#fff;box-shadow:var(--gw);transform:translateY(-1px)}}
.tbtn.primary{{background:var(--p);border-color:var(--p);color:#fff}}
.tbtn.home-btn{{font-size:16px;padding:8px 12px}}
.tbtn.primary:hover{{background:var(--pl);border-color:var(--pl)}}
.tbtn.danger{{background:transparent;border-color:var(--dn);color:var(--dn)}}
.tbtn.danger:hover{{background:var(--dn);color:#fff}}
.tbtn.icon-only{{padding:8px;width:34px;height:34px;justify-content:center;gap:0}}
.tbtn.icon-only img{{width:18px;height:18px}}
.tbtn img.btn-icon{{width:16px;height:16px;object-fit:contain;vertical-align:middle}}
.tbtn.has-custom-icon.icon-only{{background:transparent !important;border:none !important;padding:0 !important;width:38px !important;height:38px !important;box-shadow:none !important;display:inline-flex;justify-content:center;align-items:center}}
.tbtn.has-custom-icon.icon-only img.btn-icon{{width:100% !important;height:100% !important;object-fit:cover !important;transition:transform var(--sp),filter var(--sp)}}
.tbtn.has-custom-icon.icon-only:hover{{background:transparent !important;border:none !important;box-shadow:none !important;transform:none !important}}
.tbtn.has-custom-icon.icon-only:hover img.btn-icon{{transform:scale(1.08) translateY(-1px);filter:brightness(1.1)}}
.tbtn.has-custom-icon:not(.icon-only) img.btn-icon{{width:18px !important;height:18px !important;object-fit:cover !important}}
#search{{margin-left:auto;padding:8px 13px;border-radius:var(--r);border:1px solid var(--b);background:var(--c1);color:var(--tx);font-size:12px;outline:none;width:190px;transition:border-color var(--sp)}}
#search:focus{{border-color:var(--p)}}
#search::placeholder{{color:var(--td)}}

/* ── Section Header ── */
.sec-hdr{{display:flex;align-items:center;gap:10px;margin:14px 0 10px}}
.sec-ttl{{font-size:11px;text-transform:uppercase;letter-spacing:1.2px;color:var(--td);font-weight:700;white-space:nowrap}}
.sec-line{{flex:1;height:1px;background:var(--b)}}
.sec-extra{{font-size:11px;color:var(--td)}}

/* ── Deck Grid ── */
#deck-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax({("170px" if cfg.get("compact_mode") else "190px")},1fr));gap:10px;margin-bottom:14px}}
.dc{{background:var(--c1);border:1px solid var(--b);border-radius:var(--r);padding:{("11px" if cfg.get("compact_mode") else "14px")};cursor:pointer;transition:all var(--sp);position:relative;overflow:hidden;display:flex;flex-direction:column;gap:9px;user-select:none;-webkit-user-select:none}}
.dc::after{{content:'';position:absolute;top:0;left:0;right:0;height:2px;background:var(--xg);opacity:0;transition:opacity var(--sp)}}
.dc:hover{{border-color:var(--p);transform:translateY(-2px);box-shadow:var(--cg)}}
.dc:active{{transform:translateY(0);filter:brightness(0.92);transition:none}}
.dc:hover::after{{opacity:1}}
.dc.zero{{opacity:.55}}
.dc-head{{display:flex;align-items:flex-start;justify-content:space-between;gap:6px}}
.dc-emoji{{font-size:19px;flex-shrink:0;margin-bottom:2px}}
.dc-name{{font-weight:800;font-size:13px;line-height:1.3;word-break:break-word;flex:1}}
.dc-custom-icon{{width:18px;height:18px;object-fit:contain;margin-right:6px;vertical-align:-3px;display:inline-block;border-radius:3px}}
.exam-deck .dc-custom-icon{{width:14px;height:14px;vertical-align:-2px;margin-right:4px}}
.dc-sub{{font-size:10px;color:var(--td);margin-top:1px}}
.dc-ring{{flex-shrink:0}}
.dc-stats{{display:flex;gap:6px}}
.sp{{display:flex;flex-direction:column;align-items:center;flex:1;padding:5px 3px;border-radius:8px;background:var(--c2)}}
.sp-v{{font-size:15px;font-weight:900}}
.sp-l{{font-size:9px;color:var(--td);text-transform:uppercase;letter-spacing:.4px;margin-top:1px}}
.due{{color:var(--dn)}}
.lrn{{color:var(--ac)}}
.nw{{color:var(--s)}}
.dc-bar{{height:3px;background:var(--c2);border-radius:2px;overflow:hidden}}
.dc-bar-fill{{height:100%;border-radius:2px;background:var(--xg);transition:width .8s ease}}
.study-btn{{background:var(--p);color:#fff;border:none;padding:7px;border-radius:8px;cursor:pointer;font-size:11px;font-weight:700;transition:all var(--sp);text-align:center;display:none;width:100%}}
.dc:hover .study-btn{{display:block}}
.study-btn:hover{{background:var(--pl)}}

/* Folder card action buttons (always visible) */
.dc-actions{{display:flex;gap:6px;width:100%}}
.open-btn{{flex:1;background:linear-gradient(135deg,var(--p),var(--ac));color:#fff;
  border:none;padding:9px 8px;border-radius:8px;cursor:pointer;font-size:11px;
  font-weight:800;transition:all var(--sp);text-align:center;letter-spacing:.3px}}
.open-btn:hover{{transform:translateY(-1px);filter:brightness(1.15);
  box-shadow:0 4px 12px {t['primary']}55}}
.study-btn-folder{{flex:1;background:rgba(255,255,255,0.06);color:var(--tx);
  border:1px solid var(--b);padding:9px 8px;border-radius:8px;cursor:pointer;
  font-size:11px;font-weight:700;transition:all var(--sp);text-align:center}}
.study-btn-folder:hover{{background:var(--p);color:#fff;border-color:var(--p)}}
.add-dc{{background:transparent;border:2px dashed var(--b);border-radius:var(--r);padding:18px;cursor:pointer;transition:all var(--sp);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;color:var(--td);min-height:110px;font-size:12px;font-weight:700;text-align:center}}
.add-dc:hover{{border-color:var(--p);color:var(--p);background:rgba(108,92,231,.05)}}
.add-icon{{font-size:26px}}

/* ── Heatmap ── */
/* No scale() here — SVG transforms snap to (0,0), not the cell center,
   which makes the cubes "jump" instead of zoom. Use filter + stroke instead. */
.hm-cell{{transition:filter .12s ease, stroke-width .12s ease;cursor:pointer;
  stroke:rgba(255,255,255,0); stroke-width:0}}
.hm-cell:hover{{filter:brightness(1.4) drop-shadow(0 0 3px currentColor);
  stroke:rgba(255,255,255,0.8); stroke-width:1.2}}
#nx-hm-tooltip{{position:fixed;pointer-events:none;background:var(--c1);
  color:var(--tx);border:1px solid var(--b);border-radius:6px;padding:6px 10px;
  font-size:11px;font-weight:600;box-shadow:0 4px 14px rgba(0,0,0,0.5);
  z-index:9999;opacity:0;transition:opacity .12s;white-space:nowrap;
  font-variant-numeric:tabular-nums}}
#nx-hm-tooltip.show{{opacity:1}}
#nx-hm-tooltip .nx-hm-date{{color:var(--td);font-size:10px;font-weight:500;
  text-transform:uppercase;letter-spacing:.4px;margin-bottom:2px}}
#nx-hm-tooltip .nx-hm-val{{color:var(--p);font-weight:800;font-size:13px}}
#nx-hm-tooltip .nx-hm-val.fc{{color:var(--s)}}
.hm-l0{{fill:rgba(255,255,255,0.05);background:rgba(255,255,255,0.05)}}
/* Past activity uses theme primary */
.hm-hist.hm-l1{{fill:{t['primary']}33;background:{t['primary']}33}}
.hm-hist.hm-l2{{fill:{t['primary']}66;background:{t['primary']}66}}
.hm-hist.hm-l3{{fill:{t['primary']}99;background:{t['primary']}99}}
.hm-hist.hm-l4{{fill:{t['primary']}CC;background:{t['primary']}CC}}
.hm-hist.hm-l5{{fill:{t['primary']};background:{t['primary']};box-shadow:0 0 6px {t['primary']}88}}
/* Forecast uses theme secondary (cooler tone) */
.hm-fc.hm-l1{{fill:{t['secondary']}33;background:{t['secondary']}33}}
.hm-fc.hm-l2{{fill:{t['secondary']}66;background:{t['secondary']}66}}
.hm-fc.hm-l3{{fill:{t['secondary']}99;background:{t['secondary']}99}}
.hm-fc.hm-l4{{fill:{t['secondary']}CC;background:{t['secondary']}CC}}
.hm-fc.hm-l5{{fill:{t['secondary']};background:{t['secondary']};box-shadow:0 0 6px {t['secondary']}88}}
/* Backward compat: legacy .hm-cell.hm-lN without a kind class */
.hm-cell:not(.hm-fc):not(.hm-hist).hm-l1{{fill:{t['primary']}33;background:{t['primary']}33}}
.hm-cell:not(.hm-fc):not(.hm-hist).hm-l2{{fill:{t['primary']}66;background:{t['primary']}66}}
.hm-cell:not(.hm-fc):not(.hm-hist).hm-l3{{fill:{t['primary']}99;background:{t['primary']}99}}
.hm-cell:not(.hm-fc):not(.hm-hist).hm-l4{{fill:{t['primary']}CC;background:{t['primary']}CC}}
.hm-cell:not(.hm-fc):not(.hm-hist).hm-l5{{fill:{t['primary']};background:{t['primary']}}}

/* Heatmap stats row */
.hm-stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:8px;margin:8px 0 4px;padding:8px;background:var(--c2);border-radius:8px}}
.hm-stat{{text-align:center;padding:4px}}
.hm-stat-v{{font-size:18px;font-weight:800;color:var(--p);text-shadow:0 0 6px {t['primary']}33;font-variant-numeric:tabular-nums}}
.hm-stat-l{{font-size:9px;color:var(--td);text-transform:uppercase;letter-spacing:0.6px;margin-top:2px;font-weight:600}}

/* Legend */
.hm-legend{{display:flex;align-items:center;justify-content:flex-end;gap:5px;font-size:10px;opacity:.75;margin-top:4px;flex-wrap:wrap}}
.hm-legend-l{{font-weight:600;margin-right:2px}}
.hm-swatch{{display:inline-block;width:11px;height:11px;border-radius:2px}}

/* ── Widgets (Exams, Pomodoro, …) ── */
#widgets-row{{display:grid;grid-template-columns:1.5fr 1fr;gap:12px;margin-top:14px}}
@media (max-width: 900px) {{ #widgets-row{{grid-template-columns:1fr}} }}
.nx-widget{{background:var(--c1);border:1px solid var(--b);border-radius:var(--r);padding:14px}}

/* Exam widget */
.exam-row{{display:flex;justify-content:space-between;align-items:center;padding:10px 4px;border-bottom:1px solid var(--b);cursor:context-menu}}
.exam-row:last-child{{border-bottom:none}}
.exam-row:hover{{background:rgba(255,255,255,0.03)}}
.exam-row-left{{flex:1;min-width:0}}
.exam-name{{font-weight:700;color:var(--tx);font-size:13px}}
.exam-deck{{font-size:10px;color:var(--td);margin-top:1px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.exam-date{{font-size:10px;color:var(--td);margin-top:2px}}
.exam-row-right{{text-align:right;min-width:130px}}
.exam-badge{{display:inline-block;background:var(--p);color:#fff;padding:3px 10px;border-radius:100px;font-size:11px;font-weight:800;box-shadow:0 1px 3px rgba(0,0,0,0.2)}}
.exam-badge.today{{background:var(--dn);animation:pulse 1.5s infinite}}
.exam-badge.past{{background:var(--td);opacity:0.6}}
.exam-estimate{{font-size:10px;color:var(--td);margin-top:6px}}
.exam-estimate b{{color:var(--p);font-size:12px}}
@keyframes pulse{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.08)}}}}


/* ── Bottom Panels ── */
#panels{{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px}}
.panel{{background:var(--c1);border:1px solid var(--b);border-radius:var(--r);padding:14px}}
.panel-ttl{{font-size:10px;text-transform:uppercase;letter-spacing:1px;color:var(--td);margin-bottom:10px;font-weight:700}}
.ach-item{{display:flex;align-items:center;gap:9px;padding:7px;border-radius:8px;background:var(--c2);margin-bottom:5px;transition:background var(--sp)}}
.ach-item:hover{{background:var(--bg)}}
.ach-ico{{font-size:22px;width:32px;text-align:center}}
.ach-name{{font-size:12px;font-weight:700}}
.ach-desc{{font-size:10px;color:var(--td);margin-top:1px}}
.srow{{display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px solid var(--b);font-size:12px}}
.srow:last-child{{border-bottom:none}}
.srow-lbl{{color:var(--td)}}
.srow-val{{font-weight:800}}

/* ── Motivation ── */
#motiv{{text-align:center;padding:10px 20px;font-size:12px;color:var(--td);font-style:italic;margin-bottom:4px}}

/* ── Toasts ── */
#toasts{{position:fixed;top:18px;right:18px;z-index:9999;display:flex;flex-direction:column;gap:7px;pointer-events:none}}
.toast{{background:var(--c1);border:1px solid var(--b);border-left:4px solid var(--ac);border-radius:var(--r);padding:11px 15px;min-width:240px;box-shadow:0 8px 32px rgba(0,0,0,.5);display:flex;align-items:center;gap:9px;pointer-events:all;animation:tin .3s ease}}
.toast.lvl{{border-left-color:var(--p)}}
.toast.ach{{border-left-color:var(--ac)}}
.toast.ok{{border-left-color:var(--ok)}}
@keyframes tin{{from{{transform:translateX(120%);opacity:0}}to{{transform:translateX(0);opacity:1}}}}
@keyframes tout{{from{{transform:translateX(0);opacity:1}}to{{transform:translateX(120%);opacity:0}}}}
.t-ico{{font-size:22px}}
.t-title{{font-size:12px;font-weight:800}}
.t-body{{font-size:10px;color:var(--td);margin-top:1px}}

/* ── Breadcrumb navigation ── */
#bc-wrap{{margin:10px 0 6px;display:flex;align-items:center}}
#breadcrumb{{display:flex;align-items:center;gap:5px;flex:1;flex-wrap:wrap;min-height:28px}}
.bc-btn{{background:none;border:none;color:var(--td);cursor:pointer;font-size:12px;font-weight:700;padding:4px 9px;border-radius:7px;transition:all var(--sp);white-space:nowrap}}
.bc-btn:hover{{background:var(--c2);color:var(--tx)}}
.bc-btn.bc-back{{border:1px solid var(--p);color:var(--p);margin-left:auto}}
.bc-btn.bc-back:hover{{background:var(--p);color:#fff;box-shadow:var(--gw)}}
.bc-sep{{color:var(--b);font-size:14px;user-select:none}}
.bc-current{{font-size:12px;font-weight:800;color:var(--tx);padding:4px 9px}}

/* ── Deck child badge ── */
.dc-ch-badge{{font-size:10px;color:var(--p);font-weight:700;margin-top:3px;
  display:inline-flex;align-items:center;gap:4px;opacity:.95;user-select:none}}
.dc-ch-hint{{font-size:9px;opacity:.6;font-weight:600;letter-spacing:.3px}}
.dc.has-kids{{background:linear-gradient(135deg,var(--c1) 0%,var(--c2) 100%);
  border-color:rgba(255,255,255,0.1)}}
.dc.has-kids:hover{{border-color:var(--p);box-shadow:0 0 0 2px {t['primary']}33,var(--cg)}}
.dc.has-kids::before{{content:'';position:absolute;top:0;left:0;width:3px;height:100%;
  background:linear-gradient(180deg,var(--p),var(--ac));opacity:.7}}
@keyframes fadeIn{{from{{opacity:0;transform:translateY(-3px)}}to{{opacity:1;transform:translateY(0)}}}}

/* ── Misc ── */
::-webkit-scrollbar{{width:6px}}
::-webkit-scrollbar-track{{background:var(--bg)}}
::-webkit-scrollbar-thumb{{background:var(--b);border-radius:3px}}
::-webkit-scrollbar-thumb:hover{{background:var(--td)}}
""" + get_theme_css(cfg.get("theme", ""), t)


# Deck grid initial render is server-side (_render_initial_grid) for max reliability;
# drill-down navigation is client-side via JS using TREE data embedded in the HTML.


def _resolve_nav(tree_data: list, path: List[int]) -> Tuple[list, list]:
    """Walk the tree following path of deck IDs.
    Returns (nodes_to_show, breadcrumb_trail) where breadcrumb_trail is
    a list of {id, short} for each level navigated into.
    """
    current_nodes = tree_data
    trail = []
    for did in path:
        found = None
        for n in current_nodes:
            if n["id"] == did:
                found = n
                break
        if not found:
            break  # Path is stale (deck deleted?), stop here
        trail.append({"id": found["id"], "short": found["short"], "full": found["full"]})
        current_nodes = found.get("children", [])
    return current_nodes, trail


def _build_html(gam: GamificationData, cfg: dict) -> str:
    global _nav_path, _last_xp_animation_trigger
    elapsed = _nx_time.time() - _last_xp_animation_trigger
    should_animate = "true" if elapsed < 2.0 else "false"
    t = THEMES.get(cfg.get("theme", "cyberpunk"), THEMES["cyberpunk"])
    css = _build_css(t, cfg)
    tree_data = _get_tree_data(cfg)
    snd_eff_js = "true" if cfg.get("sound_effects", True) else "false"
    snd_vol_js = int(cfg.get("sound_volume", 70))

    # Custom background image — rendered via a real <img> at the very back
    # of <body> (not a pseudo-element) so themes' body::before/::after don't
    # mask it.
    bg_img_tag = ""
    _bg_path = cfg.get("custom_background", "").strip()
    if _bg_path:
        _data_url = _get_bg_data_url(_bg_path)
        if _data_url:
            bg_img_tag = f'<img id="nx-bg-img" src="{_data_url}" alt="">'

    # Resolve current navigation level
    current_nodes, trail = _resolve_nav(tree_data, _nav_path)
    # If path was stale, prune it
    if len(trail) < len(_nav_path):
        _nav_path = [t["id"] for t in trail]

    initial_grid_html = _render_initial_grid(current_nodes, cfg)
    breadcrumb_html = _render_breadcrumb(trail)
    deck_count_initial = len(current_nodes)

    d = gam.data
    level, xp_cur, xp_nxt = _level_progress(d["total_xp"])
    xp_pct = int(xp_cur / xp_nxt * 100) if xp_nxt > 0 else 0
    title = _get_title(level)
    pname = cfg.get("profile_name", "Apprenti")
    streak = d.get("streak", 0)
    coins = d.get("coins", 0)
    xp_today = d.get("xp_today", 0)

    # Dynamic theme-aware icon loading
    theme = cfg.get("theme", "cyberpunk")

    streak_icon_url = ""
    if theme != "default":
        streak_icon_url = _get_icon_data_url(theme, "streak", active_theme=theme)
    if not streak_icon_url:
        streak_icon_url = _get_icon_data_url("default", "streak", active_theme=theme)
        
    coins_icon_url = ""
    if theme != "default":
        coins_icon_url = _get_icon_data_url(theme, "coins", active_theme=theme)
    if not coins_icon_url:
        coins_icon_url = _get_icon_data_url("default", "coins", active_theme=theme)
        
    xp_icon_url = ""
    if theme != "default":
        xp_icon_url = _get_icon_data_url(theme, "xp", active_theme=theme)
    if not xp_icon_url:
        xp_icon_url = _get_icon_data_url("default", "xp", active_theme=theme)
        
    settings_icon_url = ""
    if theme != "default":
        settings_icon_url = _get_icon_data_url(theme, "settings", active_theme=theme)
    if not settings_icon_url:
        settings_icon_url = _get_icon_data_url("default", "settings", active_theme=theme)

    streak_icon = f'<img src="{streak_icon_url}" class="hstat-img" />' if streak_icon_url else '🔥'
    coins_icon = f'<img src="{coins_icon_url}" class="hstat-img" />' if coins_icon_url else '🪙'
    xp_icon = f'<img src="{xp_icon_url}" class="hstat-img" />' if xp_icon_url else '⚡'
    settings_icon = f'<img src="{settings_icon_url}" class="hstat-img" style="width: 24px; height: 24px;" alt="Settings" />' if settings_icon_url else '⚙️'

    # Avatar rendering logic
    avatar_type = cfg.get("avatar_type", "emoji")
    if avatar_type == "image":
        avatar_img_path = cfg.get("avatar_image", "")
        avatar_data_url = _get_bg_data_url(avatar_img_path) if avatar_img_path else ""
        if avatar_data_url:
            avatar = f'<img src="{avatar_data_url}" class="avatar-img" />'
        else:
            avatar = cfg.get("avatar_emoji", "🧠")
    else:
        avatar = cfg.get("avatar_emoji", "🧠")

    daily_goal = cfg.get("daily_goal_reviews", 20)
    reviews_today = d.get("reviews_today", 0)
    goal_pct = min(100, int(reviews_today / daily_goal * 100)) if daily_goal > 0 else 0
    goal_done = reviews_today >= daily_goal
    goal_txt = f"🎯 {_tr('Objectif atteint !')}" if goal_done else f"{reviews_today}/{daily_goal} {_tr('révisions')}"
    goal_color = "var(--ok)" if goal_done else "var(--ac)"

    hud_streak = (
        f'<div class="hstat"><span class="hstat-icon">{streak_icon}</span>'
        f'<span class="hstat-val">{streak}</span><span class="hstat-lbl">{_tr("Streak")}</span></div>'
    ) if cfg.get("show_streak", True) else ""

    hud_coins = (
        f'<div class="hstat"><span class="hstat-icon">{coins_icon}</span>'
        f'<span class="hstat-val">{coins}</span><span class="hstat-lbl">{_tr("Pièces")}</span></div>'
    ) if cfg.get("show_coins", True) else ""

    hud_xp = (
        f'<div class="hstat"><span class="hstat-icon">{xp_icon}</span>'
        f'<span class="hstat-val">{xp_today}</span><span class="hstat-lbl">{_tr("XP Auj.")}</span></div>'
    )

    unlocked = d.get("achievements", [])
    recent_achs = [a for a in ACHIEVEMENTS if a["id"] in unlocked][-4:][::-1]
    ach_items = "".join(
        f'<div class="ach-item"><div class="ach-ico">{a["icon"]}</div>'
        f'<div><div class="ach-name">{a["name"]}</div><div class="ach-desc">{a["desc"]}</div></div></div>'
        for a in recent_achs
    ) or f'<div style="color:var(--td);font-size:12px;text-align:center;padding:14px">{_tr("Révisez pour gagner des succès !")}</div>'

    total = d.get("total_reviews", 0)
    best_s = d.get("best_streak", 0)
    total_new = d.get("total_new_cards", 0)
    c_ok = d.get("correct_today", 0)
    c_ko = d.get("incorrect_today", 0)
    acc = f"{int(c_ok/(c_ok+c_ko)*100)}%" if (c_ok + c_ko) > 0 else "N/A"
    perf = d.get("perfect_sessions", 0)

    panels_html = ""
    if cfg.get("show_stats_panel", True):
        panels_html = (
            f'<div id="panels">'
            f'<div class="panel"><div class="panel-ttl">🏆 {_tr("Succès")} ({len(unlocked)}/{len(ACHIEVEMENTS)} {_tr("débloqués")})</div>'
            f'{ach_items}'
            f'<a class="tbtn" style="width:100%;justify-content:center;margin-top:8px" href="#"'
            f' onclick="pycmd(\'nx:achievements\');return false">{_tr("Voir tous les succès")}</a></div>'
            f'<div class="panel"><div class="panel-ttl">📊 {_tr("Statistiques")}</div>'
            f'<div class="srow"><span class="srow-lbl">{_tr("Révisions totales")}</span><span class="srow-val">{total:,}</span></div>'
            f'<div class="srow"><span class="srow-lbl">{_tr("Meilleur streak")}</span><span class="srow-val">🔥 {best_s}{_tr("j")}</span></div>'
            f'<div class="srow"><span class="srow-lbl">{_tr("Nouvelles cartes")}</span><span class="srow-val">{total_new:,}</span></div>'
            f'<div class="srow"><span class="srow-lbl">{_tr("Précision (auj.)")}</span><span class="srow-val">{acc}</span></div>'
            f'<div class="srow"><span class="srow-lbl">{_tr("XP Total")}</span><span class="srow-val">{d["total_xp"]:,}</span></div>'
            f'<div class="srow"><span class="srow-lbl">{_tr("Sessions parfaites")}</span><span class="srow-val">{perf}</span></div>'
            f'</div></div>'
        )

    motivation = ""
    if cfg.get("motivational_messages", True):
        motivation = f'<div id="motiv">"{_tr(random.choice(MOTIVATIONAL_MESSAGES))}"</div>'

    heatmap_html = _render_heatmap(cfg, t)
    # Month names for the heatmap tooltip JS (escaped JSON)
    if cfg.get("language", "fr") == "en":
        month_labels_js = json.dumps(["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                                       "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    else:
        month_labels_js = json.dumps(["Jan", "Fév", "Mar", "Avr", "Mai", "Juin",
                                       "Juil", "Août", "Sep", "Oct", "Nov", "Déc"])
    exam_html = _render_exam_widget(cfg, t)
    pomodoro_html = _render_pomodoro_widget(cfg, t)
    widgets_html = (
        f'<div id="widgets-row">{exam_html}{pomodoro_html}</div>'
        if (exam_html or pomodoro_html) else ""
    )

    btn_home = _get_button_html("home", "🏠", "", "home-btn", "pycmd('nx:home')", _tr("Retour à la racine des paquets"), cfg)
    btn_study = _get_button_html("study", "▶", _tr("Réviser"), "primary", "studyVisible()", "", cfg)
    btn_add = _get_button_html("add", "+", _tr("Ajouter"), "", "pycmd('nx:add_card')", "", cfg)
    btn_browse = _get_button_html("browse", "🔍", _tr("Parcourir"), "", "pycmd('nx:browse')", "", cfg)
    btn_stats = _get_button_html("stats", "📊", _tr("Stats"), "", "pycmd('nx:stats')", "", cfg)
    btn_sync = _get_button_html("sync", "🔄", _tr("Sync"), "", "pycmd('nx:sync')", "", cfg)
    btn_create = _get_button_html("create", "📁", _tr("Nouveau Deck"), "", "pycmd('nx:create')", "", cfg)
    btn_ach = _get_button_html("achievements", "🏆", _tr("Succès"), "danger", "pycmd('nx:achievements')", "", cfg)

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<style>{css}</style>
</head>
<body>
{bg_img_tag}
<div id="toasts"></div>
<div id="app">

<div id="hud">
  <div id="avatar-wrap">
    <div id="avatar">{avatar}</div>
    <div id="pinfo"><div id="ptitle">{title}</div><div id="pname">{pname}</div></div>
  </div>
  <div id="lvl-section">
    <div id="lvl-header">
      <span id="lvl-badge">NV. {level}</span>
      <span id="xp-label">{xp_cur:,} / {xp_nxt:,} XP</span>
    </div>
    <div id="xp-bar" data-animate="{should_animate}"><div id="xp-fill" data-pct="{xp_pct}" style="width:0%"></div></div>
  </div>
  {hud_streak}{hud_coins}{hud_xp}
  <div class="hstat clickable hstat-settings" onclick="pycmd('nx:settings')" title="{_tr('Réglages')}">
    <span class="hstat-icon" style="display: flex; align-items: center; justify-content: center;">{settings_icon}</span>
  </div>
</div>

<div id="goal-bar-wrap">
  <span id="goal-lbl">🎯 {_tr("Objectif Quotidien")}</span>
  <div id="goal-bar">
    <div id="goal-fill" data-pct="{goal_pct}" style="width:0%"></div>
  </div>
  <span id="goal-txt" style="color:{goal_color}">{goal_txt}</span>
</div>

<div id="toolbar">
  {btn_home}
  {btn_study}
  {btn_add}
  {btn_browse}
  {btn_stats}
  {btn_sync}
  {btn_create}
  {btn_ach}
  <input id="search" type="text" placeholder="🔍 {_tr("Rechercher…")} (/)" oninput="filterDecks(this.value)">
</div>

<div id="bc-wrap"><div id="breadcrumb">{breadcrumb_html}</div></div>

<div id="deck-grid">{initial_grid_html}</div>

{panels_html}
{heatmap_html}
{widgets_html}
{motivation}
</div>

<script>
// Navigation is fully server-side via pycmd. JS here only handles:
// filtering, animations, toolbar shortcut handling, and toasts.

function esc(s) {{
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}}

function studyVisible() {{ pycmd('nx:study_visible'); }}

function filterDecks(q) {{
  q = q.toLowerCase();
  document.querySelectorAll('#deck-grid > .dc').forEach(function(card) {{
    if (!q) {{ card.style.display = ''; return; }}
    var name = card.querySelector('.dc-name');
    card.style.display = (name && name.textContent.toLowerCase().includes(q)) ? '' : 'none';
  }});
}}

function showToast(icon, ttl, body, cls) {{
  var ct = document.getElementById('toasts');
  var t = document.createElement('div');
  t.className = 'toast '+(cls||'');
  t.innerHTML = '<span class="t-ico">'+icon+'</span><div><div class="t-title">'+ttl+'</div><div class="t-body">'+body+'</div></div>';
  ct.appendChild(t);
  setTimeout(function(){{ t.style.animation='tout .3s ease forwards'; setTimeout(function(){{ t.remove(); }},300); }},3500);
}}

var soundEffectsEnabled = {snd_eff_js};
var soundVolume = {snd_vol_js};

function nxPlayXpCrescendo(pct) {{
  if (!soundEffectsEnabled || soundVolume <= 0) return;
  try {{
    var AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!AudioContext) return;
    var audioCtx = new AudioContext();
    
    var osc1 = audioCtx.createOscillator();
    var osc2 = audioCtx.createOscillator();
    var filter = audioCtx.createBiquadFilter();
    var gainNode = audioCtx.createGain();
    
    osc1.connect(filter);
    osc2.connect(filter);
    filter.connect(gainNode);
    gainNode.connect(audioCtx.destination);
    
    var duration = 0.55;
    var startFreq = 180; // deep, warm base
    var endFreq = 350 + (pct * 5.5); // ranges from 350Hz up to 900Hz
    
    osc1.type = 'sawtooth';
    osc1.frequency.setValueAtTime(startFreq, audioCtx.currentTime);
    osc1.frequency.exponentialRampToValueAtTime(endFreq, audioCtx.currentTime + duration);
    
    osc2.type = 'triangle';
    osc2.frequency.setValueAtTime(startFreq * 1.006, audioCtx.currentTime); // detuned by 0.6% for chorus
    osc2.frequency.exponentialRampToValueAtTime(endFreq * 1.006, audioCtx.currentTime + duration);
    
    // Juicy sweep filter
    filter.type = 'lowpass';
    filter.Q.setValueAtTime(7, audioCtx.currentTime); // resonant squelch
    filter.frequency.setValueAtTime(200, audioCtx.currentTime);
    filter.frequency.exponentialRampToValueAtTime(endFreq * 1.8, audioCtx.currentTime + duration);
    
    // Volume envelope
    var maxVol = 0.08 * (soundVolume / 100.0);
    gainNode.gain.setValueAtTime(0.001, audioCtx.currentTime);
    gainNode.gain.linearRampToValueAtTime(maxVol, audioCtx.currentTime + 0.06); // quick attack
    gainNode.gain.setValueAtTime(maxVol, audioCtx.currentTime + duration - 0.12);
    gainNode.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration); // smooth release
    
    if (audioCtx.state === 'suspended') {{
      audioCtx.resume();
    }}
    
    osc1.start();
    osc2.start();
    osc1.stop(audioCtx.currentTime + duration);
    osc2.stop(audioCtx.currentTime + duration);
  }} catch(e) {{
    console.error(e);
  }}
}}

// XP/goal bars: reliable animation via rAF double-frame
function nxAnimateBar(el, animate) {{
  if (!el) return;
  var pct = parseFloat(el.dataset.pct) || 0;
  if (!animate) {{
    var t = el.style.transition;
    el.style.transition = 'none';
    el.style.width = pct + '%';
    void el.offsetHeight;
    el.style.transition = t;
    return;
  }}
  el.style.transition = 'none';
  el.style.width = '0%';
  void el.offsetHeight;  // force layout flush
  el.style.transition = '';
  requestAnimationFrame(function() {{
    requestAnimationFrame(function() {{
      el.style.width = pct + '%';
      if (el.id === 'xp-fill') {{
        nxPlayXpCrescendo(pct);
      }}
    }});
  }});
}}
(function() {{
  var bar = document.getElementById('xp-bar');
  var shouldAnim = bar && bar.dataset.animate === 'true';
  nxAnimateBar(document.getElementById('xp-fill'), shouldAnim);
  nxAnimateBar(document.getElementById('goal-fill'), shouldAnim);
}})();

// Heatmap tooltip — custom HTML tooltip that follows the cursor.
// Replaces the slow native SVG <title>; no transforms used on cells.
(function() {{
  var hm = document.getElementById('heatmap');
  if (!hm) return;
  var tip = document.getElementById('nx-hm-tooltip');
  if (!tip) {{
    tip = document.createElement('div');
    tip.id = 'nx-hm-tooltip';
    document.body.appendChild(tip);
  }}
  function fmtDate(iso) {{
    try {{
      var d = new Date(iso + 'T00:00:00');
      var months = {month_labels_js};
      return d.getDate() + ' ' + months[d.getMonth()] + ' ' + d.getFullYear();
    }} catch(e) {{ return iso; }}
  }}
  hm.addEventListener('mousemove', function(e) {{
    var el = e.target;
    if (!el || !el.classList || !el.classList.contains('hm-cell')) {{
      tip.classList.remove('show');
      return;
    }}
    var iso = el.dataset.d;
    var v = parseInt(el.dataset.v) || 0;
    var kind = el.dataset.k || 'hist';
    var lbl = el.dataset.l || '';
    tip.innerHTML =
      '<div class="nx-hm-date">' + fmtDate(iso) + '</div>' +
      '<div class="nx-hm-val ' + (kind === 'fc' ? 'fc' : '') + '">' +
      v.toLocaleString() + ' ' + lbl + '</div>';
    var pad = 12;
    var x = e.clientX + pad;
    var y = e.clientY + pad;
    if (x + 200 > window.innerWidth) x = e.clientX - 200;
    if (y + 60 > window.innerHeight) y = e.clientY - 60;
    tip.style.left = x + 'px';
    tip.style.top = y + 'px';
    tip.classList.add('show');
  }});
  hm.addEventListener('mouseleave', function() {{
    tip.classList.remove('show');
  }});
}})();


document.addEventListener('keydown', function(e) {{
  if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA')) return;
  if (e.key==='a' && !e.ctrlKey && !e.metaKey) pycmd('nx:add_card');
  if (e.key==='b' && !e.ctrlKey && !e.metaKey) pycmd('nx:browse');
  if (e.key==='s' && !e.ctrlKey && !e.metaKey) pycmd('nx:sync');
  if (e.key==='Escape') pycmd('nx:back');
  if (e.key==='/') {{ var s=document.getElementById('search'); if(s){{ e.preventDefault(); s.focus(); }} }}
}});
</script>
</body>
</html>"""


# ═══════════════════════════════════════════════════════════
# GESTIONNAIRE DE LIENS
# ═══════════════════════════════════════════════════════════

def _link_handler(cmd: str) -> bool:
    global _nav_path
    if not cmd.startswith("nx:"):
        return False
    rest = cmd[3:]
    action, _, arg = rest.partition(":")

    # ── Navigation (re-renders the deck browser) ──────────────────
    if action == "open":
        try:
            did = int(arg)
            _nav_path.append(did)
            _play_sound("nav_side")
            mw.deckBrowser.show()
        except Exception:
            pass
        return True

    if action == "back":
        if _nav_path:
            _nav_path.pop()
            _play_sound("nav_side")
            mw.deckBrowser.show()
        return True

    if action == "home":
        _nav_path = []
        _play_sound("home")
        mw.deckBrowser.show()
        return True

    if action == "goto":
        # Truncate path to first N levels (arg is the level index, 1-based)
        try:
            level = int(arg)
            _nav_path = _nav_path[:level]
            _play_sound("nav_side")
            mw.deckBrowser.show()
        except Exception:
            pass
        return True

    # ── Actions ────────────────────────────────────────────────────
    if action == "study":
        try:
            _play_sound("click")
            did = int(arg)
            mw.col.decks.select(did)
            mw.moveToState("review")
        except Exception:
            mw.moveToState("review")
        return True

    if action == "study_visible":
        _play_sound("click")
        # Study the deck the user is currently looking at (top of nav path),
        # or open the global study if at root.
        if _nav_path:
            try:
                mw.col.decks.select(_nav_path[-1])
                mw.moveToState("review")
            except Exception:
                mw.moveToState("review")
        else:
            mw.moveToState("review")
        return True

    if action == "study_all":
        _play_sound("click")
        mw.moveToState("review")
        return True

    if action == "add_card":
        _play_sound("click")
        try:
            mw.onAddCard()
        except AttributeError:
            mw.deckBrowser._linkHandler("add")
        return True

    if action == "browse":
        _play_sound("click")
        mw.onBrowse()
        return True

    if action == "stats":
        _play_sound("click")
        mw.onStats()
        return True

    if action == "sync":
        _play_sound("click")
        mw.onSync()
        return True

    if action == "settings":
        _play_sound("click")
        _show_settings()
        return True

    if action == "achievements":
        _play_sound("click")
        _show_achievements()
        return True

    if action == "menu":
        _play_sound("click")
        try:
            did = int(arg)
            _show_deck_context_menu(did)
        except Exception:
            pass
        return True

    if action == "create":
        _play_sound("click")
        try:
            mw.deckBrowser._linkHandler("create")
        except Exception:
            try:
                from aqt.utils import getOnlyText
                name = getOnlyText("Nom du nouveau paquet :")
                if name:
                    mw.col.decks.id(name)
                    mw.deckBrowser.show()
            except Exception:
                pass
        return True

    if action == "import":
        _play_sound("click")
        try:
            mw.onImport()
        except Exception:
            try:
                from aqt.import_export.importing import import_file
                import_file(mw)
            except Exception:
                pass
        return True

    if action == "shared":
        _play_sound("click")
        try:
            mw.deckBrowser._linkHandler("shared")
        except Exception:
            try:
                from aqt.utils import openLink
                openLink("https://ankiweb.net/shared/decks/")
            except Exception:
                pass
        return True

    if action == "pomo_complete":
        if gam_data:
            today_iso = date.today().isoformat()
            pomo = gam_data.data.setdefault("pomodoro", {"focus_min": 25, "break_min": 5, "completed_today": 0, "last_date": None})
            if pomo.get("last_date") != today_iso:
                pomo["completed_today"] = 0
                pomo["last_date"] = today_iso
            pomo["completed_today"] = pomo.get("completed_today", 0) + 1
            gam_data.save()
            _play_sound("success")
            tooltip(f'<b>🍅 Pomodoro terminé !</b><br>{pomo["completed_today"]} session(s) aujourd\'hui', period=2500)
        return True

    # UI sound effects triggered from JS via pycmd
    if action == "sound":
        _play_sound(arg or "click")
        return True

    return False


def _show_deck_context_menu(deck_id: int) -> None:
    """Show a Qt context menu at the cursor position with deck actions."""
    if not mw.col:
        return
    deck = mw.col.decks.get(deck_id, default=False)
    if not deck:
        return
    full_name = deck["name"]
    short_name = full_name.split("::")[-1]

    menu = QMenu(mw)
    title_act = menu.addAction(f"📚  {short_name}")
    title_act.setEnabled(False)
    menu.addSeparator()

    act_study = menu.addAction(f"▶  {_tr('Étudier ce deck')}")
    act_browse = menu.addAction(f"🔍  {_tr('Parcourir les cartes')}")
    menu.addSeparator()
    act_exam = menu.addAction(f"📅  {_tr('Définir date d examen…')}")
    has_exam = str(deck_id) in (gam_data.data.get("exam_dates", {}) if gam_data else {})
    act_clear_exam = menu.addAction(f"🗑️  {_tr('Effacer la date d examen')}") if has_exam else None
    
    # Custom deck icon actions
    act_set_icon = menu.addAction(f"🖼️  {_tr('Définir l\'icône du deck…')}")
    has_icon = _get_custom_deck_icon_path(deck_id) is not None
    act_clear_icon = menu.addAction(f"🗑️  {_tr('Supprimer l\'icône du deck')}") if has_icon else None
    
    menu.addSeparator()
    act_rename = menu.addAction(f"✏️  {_tr('Renommer…')}")
    act_rename_full = menu.addAction(f"📝  {_tr('Renommer (avec parents)…')}")
    act_options = menu.addAction(f"⚙️  {_tr('Options du deck…')}")
    menu.addSeparator()
    act_export = menu.addAction(f"📤  {_tr('Exporter…')}")
    act_empty = menu.addAction(f"🧹  {_tr('Vider les cartes apprises')}")
    menu.addSeparator()
    act_delete = menu.addAction(f"🗑️  {_tr('Supprimer')}")

    chosen = menu.exec(QCursor.pos())
    if chosen is None:
        return

    try:
        if chosen == act_study:
            mw.col.decks.select(deck_id)
            mw.moveToState("review")
        elif chosen == act_browse:
            mw.col.decks.select(deck_id)
            try:
                mw.onBrowse()
            except Exception:
                from aqt.browser import Browser
                Browser(mw)
        elif chosen == act_exam:
            _set_exam_date(deck_id, full_name)
        elif act_clear_exam is not None and chosen == act_clear_exam:
            _clear_exam_date(deck_id)
        elif chosen == act_set_icon:
            _set_custom_deck_icon(deck_id)
        elif act_clear_icon is not None and chosen == act_clear_icon:
            _clear_custom_deck_icon(deck_id)
        elif chosen == act_rename:
            _rename_deck(deck_id, full_name=False)
        elif chosen == act_rename_full:
            _rename_deck(deck_id, full_name=True)
        elif chosen == act_options:
            _open_deck_options(deck_id)
        elif chosen == act_export:
            _export_deck(deck_id)
        elif chosen == act_empty:
            _empty_deck(deck_id)
        elif chosen == act_delete:
            _delete_deck(deck_id)
    except Exception as e:
        showInfo(f"{_tr('Erreur :')} {e}")


def _get_custom_deck_icon_path(deck_id: int) -> Optional[Path]:
    if not gam_data:
        return None
    deck_icons = gam_data.data.get("deck_icons", {})
    filename = deck_icons.get(str(deck_id))
    if filename:
        p = ADDON_DIR / "user_bg" / filename
        if p.exists() and p.is_file():
            return p
    return None


def _set_custom_deck_icon(deck_id: int) -> None:
    """Prompt the user to select an image (.png or .svg) and copy it to the user_bg directory."""
    if not gam_data:
        return
    
    path, _ = QFileDialog.getOpenFileName(
        mw,
        _tr("Choisir une icône pour le deck"),
        "",
        "Images (*.png *.svg)"
    )
    if not path:
        return

    p = Path(path)
    if not p.exists() or not p.is_file():
        return

    # Ensure user_bg directory exists
    user_bg_dir = ADDON_DIR / "user_bg"
    user_bg_dir.mkdir(parents=True, exist_ok=True)

    # Generate a stable destination name using the deck ID
    ext = p.suffix.lower()
    dest_name = f"deck_icon_{deck_id}{ext}"
    dest_path = user_bg_dir / dest_name

    # Copy the selected image
    try:
        # Clean up any existing icon files for this deck ID to prevent collision/leftovers
        _delete_custom_deck_icon_files(deck_id)
        
        shutil.copy2(p, dest_path)
        
        # Save mapping in gam_data
        if "deck_icons" not in gam_data.data:
            gam_data.data["deck_icons"] = {}
        gam_data.data["deck_icons"][str(deck_id)] = dest_name
        gam_data.save()
        
        # Force redraw/refresh
        _invalidate_render_cache()
        mw.deckBrowser.show()
    except Exception as e:
        _err_msg = _tr("Erreur lors de la définition de l'icône :")
        showInfo(f"{_err_msg} {e}")


def _clear_custom_deck_icon(deck_id: int) -> None:
    """Remove the custom icon for a given deck ID."""
    if not gam_data:
        return
    try:
        _delete_custom_deck_icon_files(deck_id)
        
        # Remove from mapping
        if "deck_icons" in gam_data.data:
            gam_data.data["deck_icons"].pop(str(deck_id), None)
            gam_data.save()
            
        # Force redraw/refresh
        _invalidate_render_cache()
        mw.deckBrowser.show()
    except Exception as e:
        _err_msg = _tr("Erreur lors de la suppression de l'icône :")
        showInfo(f"{_err_msg} {e}")


def _delete_custom_deck_icon_files(deck_id: int) -> None:
    """Helper to delete all possible icon files for a deck ID from the user_bg directory."""
    user_bg_dir = ADDON_DIR / "user_bg"
    if not user_bg_dir.exists():
        return
    for ext in [".png", ".svg", ".jpg", ".jpeg", ".webp"]:
        f = user_bg_dir / f"deck_icon_{deck_id}{ext}"
        if f.exists():
            try:
                f.unlink()
            except Exception:
                pass


def _set_exam_date(deck_id: int, deck_name: str) -> None:
    """Open a date picker dialog to set the exam date for this deck."""
    if not gam_data:
        return
    dlg = QDialog(mw)
    dlg.setWindowTitle(_tr("Date d examen"))
    layout = QVBoxLayout(dlg)
    layout.addWidget(QLabel(f"<b>{deck_name}</b>"))
    layout.addWidget(QLabel(_tr("Date d examen :")))
    picker = QDateEdit()
    picker.setCalendarPopup(True)
    picker.setMinimumDate(QDate.currentDate())
    # Pre-fill with existing date if any
    existing = gam_data.data.get("exam_dates", {}).get(str(deck_id))
    if existing:
        try:
            picker.setDate(QDate.fromString(existing["date"], "yyyy-MM-dd"))
        except Exception:
            picker.setDate(QDate.currentDate().addDays(30))
    else:
        picker.setDate(QDate.currentDate().addDays(30))
    layout.addWidget(picker)
    layout.addWidget(QLabel(_tr("Étiquette (optionnel) :")))
    label_edit = QLineEdit()
    if existing:
        label_edit.setText(existing.get("label", ""))
    label_edit.setPlaceholderText(_tr("ex: Examen final, Partiel…"))
    layout.addWidget(label_edit)
    btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
    btns.accepted.connect(dlg.accept)
    btns.rejected.connect(dlg.reject)
    layout.addWidget(btns)
    if dlg.exec() == QDialog.DialogCode.Accepted:
        date_str = picker.date().toString("yyyy-MM-dd")
        if "exam_dates" not in gam_data.data:
            gam_data.data["exam_dates"] = {}
        gam_data.data["exam_dates"][str(deck_id)] = {
            "date": date_str,
            "label": label_edit.text().strip() or deck_name.split("::")[-1],
            "deck_name": deck_name,
        }
        gam_data.save()
        mw.deckBrowser.show()


def _clear_exam_date(deck_id: int) -> None:
    if not gam_data:
        return
    gam_data.data.get("exam_dates", {}).pop(str(deck_id), None)
    gam_data.save()
    mw.deckBrowser.show()


def _rename_deck(deck_id: int, full_name: bool) -> None:
    deck = mw.col.decks.get(deck_id, default=False)
    if not deck:
        return
    current = deck["name"] if full_name else deck["name"].split("::")[-1]
    label = _tr("Nouveau nom complet (utiliser :: pour les parents)") if full_name else _tr("Nouveau nom")
    new_name, ok = QInputDialog.getText(mw, _tr("Renommer le deck"), label, text=current)
    if not ok or not new_name.strip():
        return
    new_name = new_name.strip()
    if not full_name:
        # Keep the parent path; replace only the leaf
        parts = deck["name"].split("::")
        parts[-1] = new_name
        new_name = "::".join(parts)
    try:
        mw.col.decks.rename(deck, new_name)
        mw.deckBrowser.show()
    except Exception as e:
        showInfo(f"{_tr('Impossible de renommer :')} {e}")


def _open_deck_options(deck_id: int) -> None:
    mw.col.decks.select(deck_id)
    try:
        from aqt.deckoptions import DeckOptionsDialog
        DeckOptionsDialog(mw, mw.col.decks.get(deck_id))
    except Exception:
        try:
            mw.deckBrowser._options(deck_id)
        except Exception:
            try:
                mw.onDeckConf()
            except Exception:
                pass


def _export_deck(deck_id: int) -> None:
    mw.col.decks.select(deck_id)
    try:
        from aqt.exporting import ExportDialog
        ExportDialog(mw, did=deck_id)
    except Exception:
        try:
            from aqt.import_export.exporting import ExportDialog as ExportDialog2
            ExportDialog2(mw, did=deck_id)
        except Exception:
            showInfo("Export indisponible sur cette version d'Anki.")


def _empty_deck(deck_id: int) -> None:
    if QMessageBox.question(
        mw, "Vider les cartes apprises",
        "Supprimer toutes les cartes apprises de ce deck ? Cette action est irréversible.",
    ) != QMessageBox.StandardButton.Yes:
        return
    try:
        mw.col.sched.empty_filtered_deck(deck_id)
    except Exception:
        pass
    mw.deckBrowser.show()


def _delete_deck(deck_id: int) -> None:
    deck = mw.col.decks.get(deck_id, default=False)
    if not deck:
        return
    if QMessageBox.question(
        mw, _tr("Supprimer le deck"),
        f"{_tr('Supprimer définitivement le deck et toutes ses cartes ?')}\n\n« {deck['name']} »",
    ) != QMessageBox.StandardButton.Yes:
        return
    try:
        mw.col.decks.remove([deck_id])
    except Exception as e:
        showInfo(f"{_tr('Erreur lors de la suppression :')} {e}")
        return
    # If we deleted a deck we were navigated into, pop the path
    global _nav_path
    _nav_path = [d for d in _nav_path if d != deck_id]
    mw.deckBrowser.show()


# ═══════════════════════════════════════════════════════════
# BARRES NATIVES — THEMING
# ═══════════════════════════════════════════════════════════

def _render_nexus_bottom(browser_self):
    """Replace Anki's native bottom bar with themed version.

    The bottom bar lives in a separate webview, so we must configure its
    bridge command independently of the main deck browser webview.
    """
    cfg = _get_config()
    is_aero = cfg.get("theme") == "frutiger_aero"
    t = THEMES.get(cfg.get("theme", "cyberpunk"), THEMES["cyberpunk"])

    if is_aero:
        bottom_css = (
            "*{margin:0;padding:0;box-sizing:border-box}"
            "body{background:linear-gradient(180deg,#1a1a1a 0%,#0a0a0a 50%,#000 100%);"
            "border-top:1px solid rgba(126,211,33,0.3);"
            "box-shadow:inset 0 1px 0 rgba(255,255,255,0.08),inset 0 8px 12px rgba(0,0,0,0.5);"
            "padding:7px 14px;display:flex;align-items:center;justify-content:center;gap:10px;"
            "font-family:'Segoe UI',Frutiger,Calibri,sans-serif}"
            "a{display:inline-flex;align-items:center;gap:5px;padding:6px 16px;"
            "border-radius:6px;border:1px solid rgba(0,0,0,0.6);"
            "background:linear-gradient(180deg,rgba(120,180,80,0.95) 0%,rgba(90,150,50,1) 49%,"
            "rgba(50,110,20,1) 50%,rgba(70,140,40,1) 100%);"
            "color:#fff;text-decoration:none;font-size:12px;font-weight:700;cursor:pointer;"
            "text-shadow:0 -1px 0 rgba(0,0,0,0.4),0 1px 1px rgba(255,255,255,0.2);"
            "box-shadow:inset 0 1px 0 rgba(255,255,255,0.5),inset 0 -1px 1px rgba(0,0,0,0.3),"
            "0 2px 4px rgba(0,0,0,0.6),0 0 8px rgba(126,211,33,0.25);transition:all .18s}"
            "a:hover{background:linear-gradient(180deg,rgba(160,220,100,1) 0%,rgba(120,190,60,1) 49%,"
            "rgba(80,150,30,1) 50%,rgba(100,180,50,1) 100%);"
            "box-shadow:inset 0 1px 0 rgba(255,255,255,0.6),0 3px 8px rgba(126,211,33,0.5),"
            "0 0 15px rgba(126,211,33,0.45)}"
        )
    else:
        bottom_css = (
            "*{margin:0;padding:0;box-sizing:border-box}"
            f"body{{background:{t['bg']};border-top:1px solid {t['border']};"
            "padding:7px 14px;display:flex;align-items:center;justify-content:center;gap:8px;"
            "font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}"
            "a{display:inline-flex;align-items:center;gap:5px;padding:5px 14px;"
            f"border-radius:8px;border:1px solid {t['border']};background:{t['bg_card']};"
            f"color:{t['text']};text-decoration:none;font-size:12px;font-weight:600;"
            "cursor:pointer;transition:all .2s}"
            f"a:hover{{background:{t['primary']};border-color:{t['primary']};color:#fff}}"
        )

    html = (
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>'
        f'{bottom_css}'
        f'</style></head><body>'
        f'<a href="#" onclick="pycmd(\'nx:shared\');return false">{_tr("Partages")}</a>'
        f'<a href="#" onclick="pycmd(\'nx:create\');return false">{_tr("Créer un paquet")}</a>'
        f'<a href="#" onclick="pycmd(\'nx:import\');return false">{_tr("Importer")}</a>'
        f'</body></html>'
    )

    bottom_web = None
    try:
        bottom_web = browser_self.bottom.web
    except Exception:
        try:
            bottom_web = browser_self.mw.bottomWeb
        except Exception:
            return

    # Configure bridge BEFORE setting HTML so pycmd is routed correctly
    def _bottom_bridge(cmd: str):
        if _link_handler(cmd):
            return
        # Fallback to native deck browser handler for unknown commands
        try:
            browser_self._linkHandler(cmd)
        except Exception:
            pass

    try:
        bottom_web.set_bridge_command(_bottom_bridge, browser_self)
    except Exception:
        pass
    try:
        bottom_web.stdHtml(html)
    except Exception:
        pass
    # Re-apply bridge after stdHtml in case it was reset
    try:
        bottom_web.set_bridge_command(_bottom_bridge, browser_self)
    except Exception:
        pass


def _inject_toolbar_theme():
    """Inject theme CSS into Anki's native top toolbar webview."""
    cfg = _get_config()
    is_aero = cfg.get("theme") == "frutiger_aero"
    t = THEMES.get(cfg.get("theme", "cyberpunk"), THEMES["cyberpunk"])
    if is_aero:
        css = (
            "body,html{background:linear-gradient(180deg,#1a1a1a 0%,#0a0a0a 100%)!important;"
            "margin:0!important;font-family:'Segoe UI',Frutiger,Calibri,sans-serif!important}"
            ".toolbar{background:linear-gradient(180deg,#2a2a2a 0%,#0d0d0d 50%,#1a1a1a 100%)!important;"
            "border-bottom:1px solid rgba(126,211,33,0.4)!important;"
            "box-shadow:inset 0 1px 0 rgba(255,255,255,0.1),inset 0 -1px 0 rgba(0,0,0,0.6),"
            "0 2px 8px rgba(0,0,0,0.7)!important}"
            "a,.hitem{color:#E8FFE0!important;opacity:.9;transition:all .15s;"
            "text-shadow:0 1px 2px rgba(0,0,0,0.9),0 0 6px rgba(126,211,33,0.3)!important;"
            "font-weight:700!important}"
            "a:hover,.hitem:hover{opacity:1;color:#B8E986!important;"
            "text-shadow:0 0 10px rgba(126,211,33,0.6),0 1px 2px rgba(0,0,0,0.9)!important}"
            "tr,td{background:transparent!important;border:none!important}"
        )
    else:
        css = (
            f"body,html{{background:{t['bg']}!important;margin:0!important}}"
            f".toolbar{{background:{t['bg_card']}!important;border-bottom:1px solid {t['border']}!important}}"
            f"a,.hitem{{color:{t['text']}!important;opacity:.85;transition:color .15s,opacity .15s}}"
            f"a:hover,.hitem:hover{{opacity:1;color:{t['primary_light']}!important}}"
            f"tr,td{{background:{t['bg_card']}!important;border:none!important}}"
        )
    js = f"(function(){{var s=document.getElementById('nx-t');if(!s){{s=document.createElement('style');s.id='nx-t';document.head.appendChild(s)}}s.textContent={json.dumps(css)}}})()"
    try:
        mw.toolbar.web.eval(js)
    except Exception:
        pass


# ═══════════════════════════════════════════════════════════
# THÉMATISATION DU REVIEWER
# ═══════════════════════════════════════════════════════════

def _build_reviewer_css(t: dict, theme_key: str) -> str:
    """Build CSS to theme the reviewer (card area + answer buttons + bottom bar).
    Targets every selector Anki uses across versions for answer buttons.
    """
    P = t["primary"]; PL = t["primary_light"]; S = t["secondary"]
    AGAIN = t.get("danger", "#FF6B6B")
    HARD = "#FFA940"  # orange semantics universally
    GOOD = t.get("success", "#00B894")
    EASY = S if (theme_key != "metro") else "#0078D7"

    # Light text on dark themes, dark text on light themes
    is_dark = sum(_hex_to_rgb(t["bg"])) < 380 if not t["bg"].startswith("rgba") else True
    btn_text = "#FFFFFF"

    # Pick a button radius matching the theme aesthetic
    radius_map = {
        "metro": "0", "windows_xp": "3px", "wii": "100px",
        "liquidglass": "14px", "frutiger_aero": "6px",
        "vista_glass": "5px", "dorfic": "10px", "calm_meadow": "8px",
    }
    radius = radius_map.get(theme_key, "8px")

    # Generic base — bottom bar only (the card itself keeps Anki's native styling)
    base_css = f"""
/* Bottom bar surrounding area (this <body> = the bottom webview, NOT the card) */
body, html {{
  background: {t['bg']} !important;
  color: {t['text']} !important;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  overflow: visible !important;
}}
.bottom, #middle, table.bottombuttons, table.review-bar {{
  background: {t['bg']} !important;
  color: {t['text']} !important;
  border-top: 1px solid {t['border']} !important;
}}

/* Generic button styling */
button {{
  font-family: -apple-system, 'Segoe UI', sans-serif !important;
  font-weight: 700 !important;
  border-radius: {radius} !important;
  padding: 4px 16px !important;
  cursor: pointer !important;
  transition: all .15s ease !important;
  min-width: 80px;
  font-size: 13px !important;
}}
button:hover {{ filter: brightness(1.12); transform: translateY(-1px); }}
button:active {{ transform: translateY(1px); filter: brightness(0.92); }}

/* Timing interval labels above answer buttons */
.stattxt {{
  font-size: 11px !important;
  line-height: 1.1 !important;
  padding: 0 !important;
  margin: 0 !important;
}}

/* "Show answer" button (Show Answer / Afficher la réponse) */
#ansbut, button.focus, button#defaultbutton {{
  background: linear-gradient(180deg, {PL}, {P}) !important;
  color: {btn_text} !important;
  border: 1px solid {P} !important;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.25), 0 2px 6px rgba(0,0,0,0.2) !important;
}}

/* Anki uses several selectors for the 4 answer buttons. Cover all of them: */

/* Ease 1: Again */
#defease1, .ease1, button[data-ease="1"], button#ease1,
.bottombuttons td:nth-child(2) button {{
  background: linear-gradient(180deg, color-mix(in srgb, {AGAIN} 80%, white 20%), {AGAIN}) !important;
  background-color: {AGAIN} !important;
  color: #FFFFFF !important;
  border: 1px solid color-mix(in srgb, {AGAIN} 70%, black 30%) !important;
  text-shadow: 0 1px 1px rgba(0,0,0,0.3) !important;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.3), 0 2px 6px rgba(0,0,0,0.2) !important;
}}

/* Ease 2: Hard */
#defease2, .ease2, button[data-ease="2"], button#ease2,
.bottombuttons td:nth-child(3) button {{
  background: linear-gradient(180deg, color-mix(in srgb, {HARD} 80%, white 20%), {HARD}) !important;
  background-color: {HARD} !important;
  color: #FFFFFF !important;
  border: 1px solid color-mix(in srgb, {HARD} 70%, black 30%) !important;
  text-shadow: 0 1px 1px rgba(0,0,0,0.3) !important;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.3), 0 2px 6px rgba(0,0,0,0.2) !important;
}}

/* Ease 3: Good */
#defease3, .ease3, button[data-ease="3"], button#ease3,
.bottombuttons td:nth-child(4) button {{
  background: linear-gradient(180deg, color-mix(in srgb, {GOOD} 80%, white 20%), {GOOD}) !important;
  background-color: {GOOD} !important;
  color: #FFFFFF !important;
  border: 1px solid color-mix(in srgb, {GOOD} 70%, black 30%) !important;
  text-shadow: 0 1px 1px rgba(0,0,0,0.3) !important;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.3), 0 2px 6px rgba(0,0,0,0.2) !important;
}}

/* Ease 4: Easy */
#defease4, .ease4, button[data-ease="4"], button#ease4,
.bottombuttons td:nth-child(5) button {{
  background: linear-gradient(180deg, color-mix(in srgb, {EASY} 80%, white 20%), {EASY}) !important;
  background-color: {EASY} !important;
  color: #FFFFFF !important;
  border: 1px solid color-mix(in srgb, {EASY} 70%, black 30%) !important;
  text-shadow: 0 1px 1px rgba(0,0,0,0.3) !important;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.3), 0 2px 6px rgba(0,0,0,0.2) !important;
}}

/* Timer & remaining count */
#time, .stattxt, #remaining {{
  color: {t['text_dim']} !important;
  font-family: 'Segoe UI', sans-serif !important;
}}

/* Ensure table cells don't add extra spacing */
#middle td {{
  padding: 1px 3px !important;
  vertical-align: middle !important;
}}
"""

    # Per-theme overrides for highly-distinctive looks
    if theme_key in ("frutiger_aero", "frutiger_aero_blue", "frutiger_aero_red",
                     "frutiger_aero_yellow", "frutiger_aero_gray"):
        # Glassy Vista-style buttons with the iconic 50/50 split gradient
        def aero_btn(color):
            r, g, b = _hex_to_rgb(color)
            light = f"rgb({min(255,r+50)},{min(255,g+50)},{min(255,b+50)})"
            dark = f"rgb({max(0,r-60)},{max(0,g-60)},{max(0,b-60)})"
            return (
                f"background:linear-gradient(180deg,{light} 0%,{color} 49%,{dark} 50%,{color} 100%)!important;"
                f"color:#FFFFFF!important;border:1px solid rgba(0,0,0,0.6)!important;"
                f"text-shadow:0 -1px 0 rgba(0,0,0,0.4),0 1px 1px rgba(255,255,255,0.2)!important;"
                f"box-shadow:inset 0 1px 0 rgba(255,255,255,0.5),inset 0 -1px 1px rgba(0,0,0,0.3),"
                f"0 2px 4px rgba(0,0,0,0.5),0 0 8px rgba({r},{g},{b},0.4)!important;"
                f"border-radius:6px!important;font-weight:700!important;"
            )
        base_css += f"""
body, html {{ background: #0A0F0A !important; color: {t['text']} !important; }}
.bottom, #middle, table.bottombuttons {{
  background: linear-gradient(180deg,#1a1f1a,#080d08) !important;
  border-top: 1px solid {t['border']} !important;
}}
#ansbut, button.focus, button#defaultbutton {{ {aero_btn(S)} }}
#defease1, .ease1, button[data-ease="1"], button#ease1, .bottombuttons td:nth-child(2) button {{ {aero_btn(AGAIN)} }}
#defease2, .ease2, button[data-ease="2"], button#ease2, .bottombuttons td:nth-child(3) button {{ {aero_btn(HARD)} }}
#defease3, .ease3, button[data-ease="3"], button#ease3, .bottombuttons td:nth-child(4) button {{ {aero_btn(GOOD)} }}
#defease4, .ease4, button[data-ease="4"], button#ease4, .bottombuttons td:nth-child(5) button {{ {aero_btn(EASY)} }}
"""

    elif theme_key == "metro":
        base_css += """
body, html { background: #000000 !important; color: #FFFFFF !important; font-family: 'Segoe UI', sans-serif !important; }
.bottom, #middle, table.bottombuttons { background: #000000 !important; border-top: 2px solid #2D2D30 !important; }
button { border-radius: 0 !important; border: 2px solid currentColor !important; text-transform: uppercase !important; letter-spacing: 1.5px !important; font-weight: 300 !important; font-size: 12px !important; box-shadow: none !important; text-shadow: none !important; }
button:hover { background: #FFFFFF !important; color: #000000 !important; transform: none !important; }
#ansbut, button.focus, button#defaultbutton { background: #0078D7 !important; color: #FFFFFF !important; border-color: #0078D7 !important; }
#defease1, .ease1, button[data-ease="1"], button#ease1, .bottombuttons td:nth-child(2) button { background: #E81123 !important; color: #FFFFFF !important; border-color: #E81123 !important; }
#defease2, .ease2, button[data-ease="2"], button#ease2, .bottombuttons td:nth-child(3) button { background: #CA5010 !important; color: #FFFFFF !important; border-color: #CA5010 !important; }
#defease3, .ease3, button[data-ease="3"], button#ease3, .bottombuttons td:nth-child(4) button { background: #107C10 !important; color: #FFFFFF !important; border-color: #107C10 !important; }
#defease4, .ease4, button[data-ease="4"], button#ease4, .bottombuttons td:nth-child(5) button { background: #0078D7 !important; color: #FFFFFF !important; border-color: #0078D7 !important; }
"""

    elif theme_key == "wii":
        base_css += """
body, html { background: linear-gradient(180deg,#F8F8F8,#ECECEC) !important; color: #333333 !important; font-family: 'Nunito','Trebuchet MS',sans-serif !important; }
.bottom, #middle, table.bottombuttons { background: #ECECEC !important; border-top: 1px solid #D0D0D0 !important; }
button { border-radius: 100px !important; font-weight: 800 !important; padding: 10px 22px !important; }
#ansbut, button.focus, button#defaultbutton {
  background: linear-gradient(180deg,#6EC9F0,#00ACEE,#0094D0) !important;
  color: #FFFFFF !important;
  border: 1px solid #006FA0 !important;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.5),0 2px 0 #006FA0,0 4px 10px rgba(0,172,238,0.4) !important;
  text-shadow: 0 1px 1px rgba(0,60,100,0.4) !important;
}
button { box-shadow: inset 0 1px 0 rgba(255,255,255,0.4),0 2px 0 rgba(0,0,0,0.2),0 4px 8px rgba(0,0,0,0.15) !important; }
"""

    elif theme_key == "windows_xp":
        base_css += """
body, html { background: linear-gradient(180deg,#4A8FD4 0%,#5BB04E 100%) !important; color: #000000 !important; font-family: Tahoma,sans-serif !important; font-size:11px !important; }
.bottom, #middle, table.bottombuttons { background: #ECE9D8 !important; border-top: 1px solid #0A246A !important; }
button { border-radius: 3px !important; font-family: Tahoma,sans-serif !important; font-weight: 400 !important; font-size: 11px !important; padding: 4px 14px !important; }
#ansbut, button.focus, button#defaultbutton {
  background: linear-gradient(180deg,#93D54F 0%,#5BB02A 45%,#4A9220 55%,#6BC23A 100%) !important;
  color: #FFFFFF !important; border: 1px solid #2E5800 !important;
  text-shadow: 0 1px 0 rgba(0,0,0,0.4) !important;
  border-radius: 4px !important;
}
button { box-shadow: inset 0 1px 0 rgba(255,255,255,0.4),inset -1px -1px 0 rgba(0,0,0,0.1),0 1px 2px rgba(0,0,0,0.2) !important; }
"""

    elif theme_key == "liquidglass":
        base_css += """
body, html {
  background: radial-gradient(ellipse at top, rgba(168,181,255,0.2), transparent),
              radial-gradient(ellipse at bottom, rgba(255,192,240,0.18), transparent),
              #0F0F18 !important;
  color: #F0F4FF !important;
  font-family: 'Inter','SF Pro Display',sans-serif !important;
}
.bottom, #middle {
  background: transparent !important;
  border-top: none !important;
}
#middle table, table.bottombuttons, table.review-bar {
  background: rgba(255,255,255,0.04) !important;
  backdrop-filter: blur(30px) saturate(180%) !important;
  -webkit-backdrop-filter: blur(30px) saturate(180%) !important;
  border: 0.5px solid rgba(255,255,255,0.15) !important;
  border-radius: 20px !important;
  padding: 8px 16px !important;
  margin: 0 auto !important;
  display: inline-table !important;
}
button {
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border: 0.5px solid rgba(255,255,255,0.25) !important;
  font-weight: 500 !important;
  letter-spacing: -0.01em;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.3), 0 4px 16px rgba(0,0,0,0.2) !important;
}
"""

    elif theme_key == "vista_glass":
        base_css += """
body, html {
  background: linear-gradient(180deg,#B3D4E8,#D6E8F0,#C8DCE8) !important;
  color: #1F3A5F !important;
  font-family: 'Segoe UI',Calibri,sans-serif !important;
}
.bottom, #middle {
  background: transparent !important;
  border-top: none !important;
}
#middle table, table.bottombuttons, table.review-bar {
  background: rgba(255,255,255,0.7) !important;
  border: 1px solid rgba(0,80,160,0.2) !important;
  backdrop-filter: blur(20px) !important;
  -webkit-backdrop-filter: blur(20px) !important;
  border-radius: 20px !important;
  padding: 8px 16px !important;
  margin: 0 auto !important;
  display: inline-table !important;
}
button {
  background: linear-gradient(180deg,rgba(255,255,255,0.95) 0%,rgba(220,235,250,0.95) 49%,rgba(180,215,245,0.95) 50%,rgba(220,235,250,0.95) 100%) !important;
  border: 1px solid rgba(0,80,160,0.4) !important; color: #003D7A !important;
  text-shadow: 0 1px 0 rgba(255,255,255,0.9) !important;
  box-shadow: inset 0 1px 0 rgba(255,255,255,1),0 1px 2px rgba(0,80,160,0.2) !important;
  border-radius: 5px !important;
}
"""

    elif theme_key == "aqua_dream":
        base_css += """
body, html {
  background: radial-gradient(ellipse at top, rgba(126,249,255,0.4), transparent),
              linear-gradient(180deg,#0A4A5C,#117285,#0A4A5C) !important;
  color: #E6FCFF !important;
  font-family: 'Comfortaa','Segoe UI',sans-serif !important;
}
.bottom, #middle {
  background: transparent !important;
  border-top: none !important;
}
#middle table, table.bottombuttons, table.review-bar {
  background: rgba(0,217,255,0.1) !important;
  border: 1px solid rgba(126,249,255,0.4) !important;
  backdrop-filter: blur(15px) !important;
  -webkit-backdrop-filter: blur(15px) !important;
  border-radius: 20px !important;
  padding: 8px 16px !important;
  margin: 0 auto !important;
  display: inline-table !important;
}
button {
  border-radius: 22px !important; border: 1.5px solid rgba(255,255,255,0.6) !important;
  font-weight: 700 !important;
  box-shadow: inset 0 2px 0 rgba(255,255,255,0.5),0 2px 8px rgba(0,217,255,0.4),0 0 12px rgba(126,249,255,0.3) !important;
}
"""

    elif theme_key == "calm_meadow":
        base_css += """
body, html { background: linear-gradient(180deg,#F4F9EE,#EDF5E8,#E0EED5) !important; color: #2D4A33 !important; font-family: 'Inter',-apple-system,sans-serif !important; }
.bottom, #middle, table.bottombuttons { background: rgba(255,255,255,0.6) !important; backdrop-filter: blur(12px); border-top: 1px solid #D4E5C8 !important; }
button { font-weight: 500 !important; border-radius: 8px !important; box-shadow: 0 1px 2px rgba(45,74,51,0.05) !important; }
#ansbut, button.focus, button#defaultbutton { background: #7FB069 !important; color: #FFFFFF !important; border-color: #6A9956 !important; }
"""

    elif theme_key == "dorfic":
        base_css += """
body, html {
  background: radial-gradient(ellipse at 20% 0%, rgba(255,140,60,0.45), transparent),
              linear-gradient(180deg,#FFE8D0,#FFD9AC,#F5B57A) !important;
  color: #4A2810 !important; font-family: 'Inter',sans-serif !important;
}
.bottom, #middle, table.bottombuttons { background: linear-gradient(180deg,#FFF6E5,#FFE0B8) !important; border-top: 1.5px solid rgba(238,108,44,0.4) !important; }
button { font-weight: 700 !important; border-radius: 10px !important; }
#ansbut, button.focus, button#defaultbutton {
  background: linear-gradient(180deg,#FFB347,#EE6C2C,#C44536) !important;
  color: #FFFFFF !important; border-color: #A03020 !important;
  text-shadow: 0 1px 1px rgba(139,30,10,0.5) !important;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.5),0 2px 8px rgba(238,108,44,0.5) !important;
}
"""

    return base_css


def _inject_reviewer_theme():
    """Inject theme CSS into ONLY the bottom bar webview (buttons + surrounding chrome).
    The card webview is intentionally untouched so cards keep their native styling.
    """
    cfg = _get_config()
    if not cfg.get("enabled", True):
        return
    theme_key = cfg.get("theme", "cyberpunk")
    t = THEMES.get(theme_key, THEMES["cyberpunk"])
    css = _build_reviewer_css(t, theme_key)
    js = (
        "(function(){var s=document.getElementById('nx-rev');"
        "if(!s){s=document.createElement('style');s.id='nx-rev';document.head.appendChild(s)}"
        f"s.textContent={json.dumps(css)}"
        "})()"
    )
    try:
        bottom = getattr(mw.reviewer, "bottom", None)
        if bottom is not None:
            web = getattr(bottom, "web", None) or (bottom if hasattr(bottom, "eval") else None)
            if web:
                web.eval(js)
    except Exception:
        pass


# ═══════════════════════════════════════════════════════════
# REMPLACEMENT DU DECK BROWSER
# ═══════════════════════════════════════════════════════════

def _custom_deck_browser_show(self):
    global gam_data
    cfg = _get_config()
    if not cfg.get("enabled", True):
        _orig_deck_browser_show(self)
        return
    # Lazy-init gam_data — try profile path first, fall back to in-memory
    if gam_data is None:
        try:
            profile_dir = Path(mw.pm.profileFolder())
            gam_data = GamificationData(profile_dir / "anki_nexus_data.json")
        except Exception:
            gam_data = GamificationData(None)  # in-memory placeholder

    html = _build_html(gam_data, cfg)

    def _bridge(cmd: str) -> None:
        if not _link_handler(cmd):
            try:
                self._linkHandler(cmd)
            except Exception:
                pass

    try:
        self.mw.web.set_bridge_command(_bridge, self)
    except Exception:
        pass

    try:
        self.mw.web.stdHtml(html, context=self)
    except TypeError:
        self.mw.web.stdHtml(html)

    try:
        self.mw.web.set_bridge_command(_bridge, self)
    except Exception:
        pass

    # Style native bars — skip if visual config hasn't changed AND the bottom
    # bar is clean (no other screen overwrote it).  Drill-down subdeck nav
    # doesn't change theme/font, so re-painting toolbar+bottom is wasted work.
    # But if _bottom_dirty is True (set when leaving deckBrowser, e.g. after
    # reviewer/overview), we MUST repaint because Anki replaced our bottom bar.
    global _last_visual_sig, _bottom_dirty
    visual_sig = (
        cfg.get("theme"), cfg.get("font_size"), cfg.get("language"),
        cfg.get("glow_effects"), cfg.get("card_style"),
    )
    if visual_sig != _last_visual_sig or _bottom_dirty:
        _last_visual_sig = visual_sig
        _bottom_dirty = False
        _render_nexus_bottom(self)
        QTimer.singleShot(80, _inject_toolbar_theme)

    # Force focus back to the main web view after a short delay, to make sure
    # keyboard shortcuts and click events work immediately after the page loads.
    # Anki's custom bottom bar loading could otherwise steal focus.
    try:
        QTimer.singleShot(150, lambda: mw.web.setFocus())
    except Exception:
        pass



# ═══════════════════════════════════════════════════════════
# HOOKS REVIEWER
# ═══════════════════════════════════════════════════════════

def _on_answer(reviewer, card, ease):
    if not gam_data:
        return
    _invalidate_render_cache()
    is_new = getattr(card, "type", 1) == 0
    prev_level = gam_data.data.get("level", 1)
    prev_coins = gam_data.data.get("coins", 0)
    new_achs = gam_data.record_review(ease, is_new)
    goal_just_done = gam_data.check_daily_goal()
    leveled_up = gam_data.data.get("level", 1) > prev_level
    gained_coins = gam_data.data.get("coins", 0) > prev_coins

    cfg = _get_config()
    # Sound priority: level_up > achievement > goal > coin > answer click
    if leveled_up:
        _play_sound("level_up")
    elif new_achs:
        _play_sound("achievement")
    elif goal_just_done:
        _play_sound("success")
    elif gained_coins:
        _play_sound("coin")
    else:
        # Subtle click per answer; vary by ease so it doesn't feel monotonous
        _play_sound({1: "click", 2: "click_1", 3: "click_2", 4: "click_3"}.get(ease, "click_soft"))

    if cfg.get("achievement_notifications", True):
        for ach in new_achs:
            tooltip(
                f'<b>{ach["icon"]} Succès débloqué !</b><br>'
                f'<b>{ach["name"]}</b> — {ach["desc"]}<br>'
                f'<span style="color:#FDCB6E">+{ach["xp"]} XP</span>',
                period=4000
            )
    if goal_just_done:
        tooltip(
            '<b>🎯 Objectif Quotidien Atteint !</b><br>'
            f'<span style="color:#FDCB6E">+{cfg.get("xp_goal_completion", 100)} XP bonus</span>',
            period=3000
        )


def _on_reviewer_shown(*args, **kwargs):
    if gam_data:
        gam_data.start_session()
    # Inject reviewer theme CSS ONCE — bottom.web survives between cards
    QTimer.singleShot(120, _inject_reviewer_theme)


def _on_reviewer_end(*args, **kwargs):
    global _last_xp_animation_trigger, _bottom_dirty
    _last_xp_animation_trigger = _nx_time.time()
    _bottom_dirty = True  # force Nexus bottom bar repaint on return
    if not gam_data:
        return
    result = gam_data.end_session()
    if result:
        tooltip(
            f'<b>✨ Session Parfaite !</b><br>'
            f'<span style="color:#FDCB6E">+{result["bonus"]} XP bonus</span>',
            period=3000
        )


# ═══════════════════════════════════════════════════════════
# BOÎTE DE DIALOGUE PARAMÈTRES
# ═══════════════════════════════════════════════════════════

class _SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent or mw)
        self.setWindowTitle(_tr("Anki Nexus — Paramètres"))
        self.setMinimumSize(540, 600)
        self.cfg = (_get_config() or {}).copy()
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("⚙️  " + _tr("Anki Nexus — Paramètres"))
        title.setStyleSheet("font-size:16px;font-weight:bold;padding:6px 0")
        layout.addWidget(title)

        tabs = QTabWidget()
        layout.addWidget(tabs)

        tabs.addTab(self._tab_appearance(), "🎨 " + _tr("Apparence"))
        tabs.addTab(self._tab_gamification(), "⚡ " + _tr("Gamification"))
        tabs.addTab(self._tab_display(), "👁 " + _tr("Affichage"))
        tabs.addTab(self._tab_sounds(), "🔊 " + _tr("Sons"))
        tabs.addTab(self._tab_icons(), "🖼 " + _tr("Icônes"))
        tabs.addTab(self._tab_profile(), "👤 " + _tr("Profil"))
        tabs.addTab(self._tab_advanced(), "🔧 " + _tr("Avancé"))

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel |
            QDialogButtonBox.StandardButton.Apply
        )
        btns.accepted.connect(self._accept)
        btns.rejected.connect(self.reject)
        btns.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(self._apply)
        layout.addWidget(btns)

    def _form_row(self, form, label, widget, tip=""):
        lbl = QLabel(_tr(label))
        if tip:
            lbl.setToolTip(_tr(tip))
            widget.setToolTip(_tr(tip))
        form.addRow(lbl, widget)
        return widget

    def _tab_appearance(self):
        w = QWidget()
        f = QFormLayout(w)
        f.setSpacing(10)

        # Language selector
        self.w_lang = QComboBox()
        for label, val in [("Français", "fr"), ("English", "en")]:
            self.w_lang.addItem(label, val)
        cur_lang = self.cfg.get("language", "fr")
        self.w_lang.setCurrentIndex(0 if cur_lang == "fr" else 1)
        self._form_row(f, "Langue / Language :", self.w_lang, "Langue de l'interface")

        self.w_theme = QComboBox()
        for k, v in THEMES.items():
            self.w_theme.addItem(f"{v['emoji']}  {v['name']}", k)
        cur = self.cfg.get("theme", "cyberpunk")
        idx = list(THEMES.keys()).index(cur) if cur in THEMES else 0
        self.w_theme.setCurrentIndex(idx)
        self.w_theme.currentIndexChanged.connect(self._on_theme_changed)
        self._form_row(f, "Thème :", self.w_theme, "Couleurs de l'interface")

        self.w_fontsize = QComboBox()
        for label, val in [("Petit", "small"), ("Moyen", "medium"), ("Grand", "large")]:
            self.w_fontsize.addItem(_tr(label), val)
        self.w_fontsize.setCurrentIndex(["small","medium","large"].index(self.cfg.get("font_size","medium")))
        self._form_row(f, "Taille de police :", self.w_fontsize)

        self.w_cardstyle = QComboBox()
        for label, val in [("Arrondi", "rounded"), ("Carré", "sharp"), ("Pilule", "pill")]:
            self.w_cardstyle.addItem(_tr(label), val)
        self.w_cardstyle.setCurrentIndex(["rounded","sharp","pill"].index(self.cfg.get("card_style","rounded")))
        self._form_row(f, "Style des cartes :", self.w_cardstyle)

        self.w_animspd = QComboBox()
        for label, val in [("Lent", "slow"), ("Normal", "normal"), ("Rapide", "fast")]:
            self.w_animspd.addItem(_tr(label), val)
        self.w_animspd.setCurrentIndex(["slow","normal","fast"].index(self.cfg.get("animation_speed","normal")))
        self._form_row(f, "Vitesse d'animation :", self.w_animspd)

        self.w_bgpat = QComboBox()
        for label, val in [("Points", "dots"), ("Grille", "grid"), ("Aucun", "none")]:
            self.w_bgpat.addItem(_tr(label), val)
        self.w_bgpat.setCurrentIndex(["dots","grid","none"].index(self.cfg.get("background_pattern","dots")))
        self._form_row(f, "Motif de fond :", self.w_bgpat)

        # ── Custom background image ────────────────────────────────
        f.addRow(QLabel(_tr("— Fond d'écran personnalisé —")))
        bg_wrap = QWidget()
        bg_layout = QHBoxLayout(bg_wrap)
        bg_layout.setContentsMargins(0, 0, 0, 0)
        self.w_bg_path = QLineEdit(self.cfg.get("custom_background", ""))
        self.w_bg_path.setPlaceholderText(_tr("Chemin d'une image (laisser vide pour aucun)"))
        bg_browse = QPushButton(_tr("Parcourir…"))
        def _pick_bg():
            path, _ = QFileDialog.getOpenFileName(
                self, _tr("Choisir une image de fond"), "",
                "Images (*.png *.jpg *.jpeg *.webp *.bmp *.gif)"
            )
            if path:
                self.w_bg_path.setText(path)
        bg_browse.clicked.connect(_pick_bg)
        bg_clear = QPushButton("✕")
        bg_clear.setMaximumWidth(32)
        bg_clear.setToolTip(_tr("Effacer"))
        bg_clear.clicked.connect(lambda: self.w_bg_path.setText(""))
        bg_layout.addWidget(self.w_bg_path, 1)
        bg_layout.addWidget(bg_browse)
        bg_layout.addWidget(bg_clear)
        self._form_row(f, "Image de fond :", bg_wrap)

        self.w_bg_opacity = QSpinBox()
        self.w_bg_opacity.setRange(0, 100)
        self.w_bg_opacity.setSuffix(" %")
        self.w_bg_opacity.setValue(int(self.cfg.get("background_opacity", 0.35) * 100))
        self._form_row(f, "Opacité du fond :", self.w_bg_opacity, "Visibilité de l'image (0 = invisible, 100 = pleine)")

        self.w_bg_blur = QSpinBox()
        self.w_bg_blur.setRange(0, 30)
        self.w_bg_blur.setSuffix(" px")
        self.w_bg_blur.setValue(int(self.cfg.get("background_blur", 0)))
        self._form_row(f, "Flou du fond :", self.w_bg_blur, "Flou gaussien sur l'image (0 = net)")

        self.w_glow = QCheckBox(_tr("Activer les effets lumineux"))
        self.w_glow.setChecked(self.cfg.get("glow_effects", True))
        f.addRow("", self.w_glow)

        self.w_compact = QCheckBox(_tr("Mode compact (decks plus petits)"))
        self.w_compact.setChecked(self.cfg.get("compact_mode", False))
        f.addRow("", self.w_compact)

        self.w_anims = QCheckBox(_tr("Activer les animations"))
        self.w_anims.setChecked(self.cfg.get("show_animations", True))
        f.addRow("", self.w_anims)

        return w

    def _tab_gamification(self):
        w = QWidget()
        f = QFormLayout(w)
        f.setSpacing(10)

        def dbl_spin(val, mn=0.1, mx=10.0, step=0.1):
            s = QDoubleSpinBox()
            s.setRange(mn, mx); s.setSingleStep(step); s.setValue(val)
            return s

        def int_spin(val, mn=0, mx=9999):
            s = QSpinBox()
            s.setRange(mn, mx); s.setValue(val)
            return s

        self.w_mult = dbl_spin(self.cfg.get("xp_multiplier", 1.0), 0.1, 10.0)
        self._form_row(f, "Multiplicateur XP :", self.w_mult, "Multiplie tous les gains d'XP")

        f.addRow(QLabel(_tr("— XP par type de réponse —")))
        self.w_xp_again = int_spin(self.cfg.get("xp_per_again", 5), 0, 500)
        self._form_row(f, "XP — Encore :", self.w_xp_again)
        self.w_xp_hard = int_spin(self.cfg.get("xp_per_hard", 10), 0, 500)
        self._form_row(f, "XP — Difficile :", self.w_xp_hard)
        self.w_xp_good = int_spin(self.cfg.get("xp_per_good", 15), 0, 500)
        self._form_row(f, "XP — Bien :", self.w_xp_good)
        self.w_xp_easy = int_spin(self.cfg.get("xp_per_easy", 20), 0, 500)
        self._form_row(f, "XP — Facile :", self.w_xp_easy)
        self.w_xp_new = int_spin(self.cfg.get("xp_per_new_card", 12), 0, 500)
        self._form_row(f, "XP — Nouvelle carte :", self.w_xp_new)

        f.addRow(QLabel(_tr("— Bonus ─")))
        self.w_xp_streak = int_spin(self.cfg.get("xp_streak_bonus", 50), 0, 9999)
        self._form_row(f, "XP — Bonus de streak :", self.w_xp_streak)
        self.w_xp_goal = int_spin(self.cfg.get("xp_goal_completion", 100), 0, 9999)
        self._form_row(f, "XP — Objectif quotidien :", self.w_xp_goal)
        self.w_coin100 = int_spin(self.cfg.get("coin_per_100xp", 1), 0, 100)
        self._form_row(f, "Pièces par 100 XP :", self.w_coin100)

        f.addRow(QLabel(_tr("— Objectifs ─")))
        self.w_goal_rev = int_spin(self.cfg.get("daily_goal_reviews", 20), 1, 9999)
        self._form_row(f, "Objectif révisions/jour :", self.w_goal_rev)
        self.w_goal_new = int_spin(self.cfg.get("daily_goal_new", 10), 1, 9999)
        self._form_row(f, "Objectif nouvelles cartes/jour :", self.w_goal_new)

        return w

    def _tab_display(self):
        w = QWidget()
        f = QFormLayout(w)
        f.setSpacing(8)

        def chk(label, key, default=True):
            b = QCheckBox(_tr(label))
            b.setChecked(self.cfg.get(key, default))
            f.addRow("", b)
            return b

        self.w_show_streak = chk("Afficher le streak dans le HUD", "show_streak")
        self.w_show_coins = chk("Afficher les pièces dans le HUD", "show_coins")
        self.w_show_lvl = chk("Afficher le niveau", "show_level")
        self.w_show_stats = chk("Afficher le panneau statistiques/succès", "show_stats_panel")
        self.w_show_due = chk("Afficher les compteurs sur les decks", "show_due_counts")
        self.w_show_rings = chk("Afficher les anneaux de progression", "show_progress_rings")
        self.w_motiv = chk("Afficher les messages motivants", "motivational_messages")
        self.w_ach_notif = chk("Notifications de succès", "achievement_notifications")

        f.addRow(QLabel(_tr("— Activité de révision —")))
        self.w_show_heatmap = chk("Afficher la heatmap d'activité", "show_heatmap")
        self.w_heatmap_forecast = chk("Inclure le forecast (cartes à venir)", "heatmap_forecast")

        self.w_heatmap_hist = QSpinBox()
        self.w_heatmap_hist.setRange(30, 730)
        self.w_heatmap_hist.setSuffix(" " + _tr("jours"))
        self.w_heatmap_hist.setValue(int(self.cfg.get("heatmap_history_days", 365)))
        self._form_row(f, _tr("Période d'historique :"), self.w_heatmap_hist)

        self.w_heatmap_fcst = QSpinBox()
        self.w_heatmap_fcst.setRange(0, 365)
        self.w_heatmap_fcst.setSuffix(" " + _tr("jours"))
        self.w_heatmap_fcst.setValue(int(self.cfg.get("heatmap_forecast_days", 90)))
        self._form_row(f, _tr("Profondeur du forecast :"), self.w_heatmap_fcst)

        return w

    def _tab_profile(self):
        w = QWidget()
        f = QFormLayout(w)
        f.setSpacing(10)

        self.w_pname = QLineEdit(self.cfg.get("profile_name", "Apprenti"))
        self.w_pname.setMaxLength(30)
        self._form_row(f, "Nom affiché :", self.w_pname)

        # Type of Avatar Choice
        self.w_avatar_type = QComboBox()
        self.w_avatar_type.addItem(_tr("Emoji"), "emoji")
        self.w_avatar_type.addItem(_tr("Image personnalisée"), "image")
        idx = 1 if self.cfg.get("avatar_type", "emoji") == "image" else 0
        self.w_avatar_type.setCurrentIndex(idx)
        self._form_row(f, "Type d'avatar :", self.w_avatar_type)

        # Emoji Avatar Row
        self.lbl_emoji = QLabel(_tr("Emoji avatar :"))
        self.lbl_emoji.setToolTip(_tr("Un seul emoji (ex: 🧠 🦊 🐉 🌙)"))
        self.w_avatar_emoji = QLineEdit(self.cfg.get("avatar_emoji", "🧠"))
        self.w_avatar_emoji.setMaxLength(4)
        self.w_avatar_emoji.setToolTip(_tr("Un seul emoji (ex: 🧠 🦊 🐉 🌙)"))
        f.addRow(self.lbl_emoji, self.w_avatar_emoji)

        # Image Avatar Row
        self.lbl_image = QLabel(_tr("Image avatar :"))
        self.row_image_widget = QWidget()
        img_layout = QHBoxLayout(self.row_image_widget)
        img_layout.setContentsMargins(0, 0, 0, 0)
        
        self.w_avatar_path = QLineEdit(self.cfg.get("avatar_image", ""))
        self.w_avatar_path.setReadOnly(True)
        self.w_avatar_path.setPlaceholderText(_tr("Aucune image sélectionnée"))
        
        btn_pick = QPushButton("📁")
        btn_pick.setMaximumWidth(32)
        btn_pick.clicked.connect(self._pick_avatar_image)
        
        btn_clear = QPushButton("✕")
        btn_clear.setMaximumWidth(32)
        btn_clear.clicked.connect(self._clear_avatar_image)
        
        img_layout.addWidget(self.w_avatar_path, 1)
        img_layout.addWidget(btn_pick)
        img_layout.addWidget(btn_clear)
        f.addRow(self.lbl_image, self.row_image_widget)

        def toggle_avatar_fields():
            is_image = self.w_avatar_type.currentData() == "image"
            self.lbl_emoji.setVisible(not is_image)
            self.w_avatar_emoji.setVisible(not is_image)
            self.lbl_image.setVisible(is_image)
            self.row_image_widget.setVisible(is_image)

        self.w_avatar_type.currentIndexChanged.connect(toggle_avatar_fields)
        toggle_avatar_fields()

        f.addRow(QLabel(_tr("─── Réinitialisation ───")))
        reset_btn = QPushButton("🗑  " + _tr("Réinitialiser les données de gamification"))
        reset_btn.clicked.connect(self._reset_data)
        f.addRow("", reset_btn)

        if gam_data:
            d = gam_data.data
            info = QLabel(
                f"{_tr('Niveau :')} {d['level']}  •  {_tr('XP Total :')} {d['total_xp']:,}  •  "
                f"{_tr('Révisions :')} {d['total_reviews']:,}  •  {_tr('Succès :')} {len(d.get('achievements',[]))}/{len(ACHIEVEMENTS)}"
            )
            info.setWordWrap(True)
            info.setStyleSheet("color:gray;font-size:11px;padding:6px 0")
            f.addRow(_tr("Progression :"), info)

        return w

    def _pick_avatar_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, _tr("Choisir une image de profil"), "",
            "Images (*.png *.jpg *.jpeg *.webp *.gif *.bmp)"
        )
        if path:
            self.w_avatar_path.setText(path)

    def _clear_avatar_image(self):
        self.w_avatar_path.clear()

    def _tab_sounds(self):
        w = QWidget()
        f = QFormLayout(w)
        f.setSpacing(10)

        # Master toggle
        self.w_sound_on = QCheckBox(_tr("Activer les effets sonores"))
        self.w_sound_on.setChecked(self.cfg.get("sound_effects", True))
        f.addRow("", self.w_sound_on)

        # Volume
        vol_wrap = QWidget()
        vol_layout = QHBoxLayout(vol_wrap)
        vol_layout.setContentsMargins(0, 0, 0, 0)
        self.w_sound_volume = QSlider(Qt.Orientation.Horizontal)
        self.w_sound_volume.setRange(0, 100)
        self.w_sound_volume.setValue(int(self.cfg.get("sound_volume", 70)))
        self.w_sound_volume.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.w_sound_volume.setTickInterval(10)
        self.w_sound_vol_lbl = QLabel(f"{self.w_sound_volume.value()} %")
        self.w_sound_vol_lbl.setMinimumWidth(48)
        self.w_sound_volume.valueChanged.connect(
            lambda v: self.w_sound_vol_lbl.setText(f"{v} %")
        )
        vol_layout.addWidget(self.w_sound_volume, 1)
        vol_layout.addWidget(self.w_sound_vol_lbl)
        f.addRow(_tr("Volume :"), vol_wrap)

        f.addRow(QLabel(_tr("— Catégories de sons —")))
        self.w_snd_click = QCheckBox(_tr("Sons de réponse (clic, click_1/2/3)"))
        self.w_snd_click.setChecked(self.cfg.get("sound_clicks", True))
        f.addRow("", self.w_snd_click)

        self.w_snd_nav = QCheckBox(_tr("Navigation (ouvrir/retour/accueil)"))
        self.w_snd_nav.setChecked(self.cfg.get("sound_nav", True))
        f.addRow("", self.w_snd_nav)

        self.w_snd_success = QCheckBox(_tr("Succès, objectifs et level-up"))
        self.w_snd_success.setChecked(self.cfg.get("sound_success", True))
        f.addRow("", self.w_snd_success)

        self.w_snd_coin = QCheckBox(_tr("Gain de pièces"))
        self.w_snd_coin.setChecked(self.cfg.get("sound_coin", True))
        f.addRow("", self.w_snd_coin)

        self.w_snd_sync = QCheckBox(_tr("Sync terminée"))
        self.w_snd_sync.setChecked(self.cfg.get("sound_sync", True))
        f.addRow("", self.w_snd_sync)

        self.w_snd_popup = QCheckBox(_tr("Ouverture de fenêtres (paramètres, succès)"))
        self.w_snd_popup.setChecked(self.cfg.get("sound_popup", True))
        f.addRow("", self.w_snd_popup)

        # Test buttons
        test_wrap = QWidget()
        test_l = QHBoxLayout(test_wrap)
        test_l.setContentsMargins(0, 8, 0, 0)
        for label, snd in [
            ("Clic", "click"), ("Navig.", "nav_side"), ("Home", "home"),
            ("Succès", "success"), ("Level up", "level_up"),
            ("Pièce", "coin"), ("Sync", "sync_done"),
        ]:
            btn = QPushButton("▶ " + _tr(label))
            btn.clicked.connect(lambda _, s=snd: _play_sound_raw(s, self.w_sound_volume.value() / 100.0, self.w_theme.currentData()))
            test_l.addWidget(btn)
        test_l.addStretch()
        f.addRow(_tr("Tester :"), test_wrap)

        # Personalization section
        self.w_snd_cust_hdr = QLabel(_tr("— Personnalisation du thème —"))
        f.addRow(self.w_snd_cust_hdr)
        
        # Legend for sound buttons
        snd_legend = QWidget()
        snd_legend_l = QHBoxLayout(snd_legend)
        snd_legend_l.setContentsMargins(5, 0, 5, 2)
        snd_legend_l.setSpacing(15)
        
        lbl_play_desc = QLabel("<b>▶</b> " + _tr("Tester"))
        lbl_play_desc.setStyleSheet("color: #888888; font-size: 11px;")
        lbl_up_desc = QLabel("<b>📁</b> " + _tr("Charger (.wav, .mp3)"))
        lbl_up_desc.setStyleSheet("color: #888888; font-size: 11px;")
        lbl_res_desc = QLabel("<b>✕</b> " + _tr("Réinitialiser"))
        lbl_res_desc.setStyleSheet("color: #888888; font-size: 11px;")
        
        snd_legend_l.addWidget(lbl_play_desc)
        snd_legend_l.addWidget(lbl_up_desc)
        snd_legend_l.addWidget(lbl_res_desc)
        snd_legend_l.addStretch()
        f.addRow("", snd_legend)
        
        scroll_snd = QScrollArea()
        scroll_snd.setWidgetResizable(True)
        scroll_snd.setMinimumHeight(240)
        scroll_snd_inner = QWidget()
        scroll_snd_layout = QVBoxLayout(scroll_snd_inner)
        scroll_snd_layout.setSpacing(6)
        scroll_snd_layout.setContentsMargins(5, 5, 5, 5)
        
        self.sound_rows = {}  # key -> (status_lbl, reset_btn)
        
        sounds_list = [
            ("click", _tr("Clic principal")),
            ("click_soft", _tr("Clic doux")),
            ("click_1", _tr("Clic alternatif 1")),
            ("click_2", _tr("Clic alternatif 2")),
            ("click_3", _tr("Clic alternatif 3")),
            ("nav_side", _tr("Navigation")),
            ("home", _tr("Retour Accueil (🏠)")),
            ("success", _tr("Succès")),
            ("level_up", _tr("Montée de niveau")),
            ("coin", _tr("Gain de pièces")),
            ("sync_done", _tr("Synchronisation terminée")),
            ("popup_open", _tr("Ouverture fenêtre")),
            ("popup_close", _tr("Fermeture fenêtre")),
            ("achievement", _tr("Succès débloqué")),
            ("xp_fill", _tr("Remplissage XP")),
        ]
        
        btn_style = (
            "QPushButton {"
            "  background: rgba(255, 255, 255, 0.08);"
            "  border: 1px solid rgba(255, 255, 255, 0.12);"
            "  border-radius: 4px;"
            "  color: #ffffff;"
            "  font-family: 'Segoe UI', Arial, sans-serif;"
            "  font-size: 11px;"
            "  font-weight: bold;"
            "  min-width: 24px;"
            "  max-width: 24px;"
            "  min-height: 24px;"
            "  max-height: 24px;"
            "  padding: 0px;"
            "  margin: 0px;"
            "}"
            "QPushButton:hover {"
            "  background: rgba(255, 255, 255, 0.16);"
            "  border: 1px solid rgba(255, 255, 255, 0.25);"
            "}"
            "QPushButton:pressed {"
            "  background: rgba(255, 255, 255, 0.03);"
            "}"
            "QPushButton:disabled {"
            "  background: rgba(255, 255, 255, 0.01);"
            "  border: 1px solid rgba(255, 255, 255, 0.03);"
            "  color: rgba(255, 255, 255, 0.15);"
            "}"
        )
        
        for key, val in sounds_list:
            row_w = QWidget()
            row_l = QHBoxLayout(row_w)
            row_l.setContentsMargins(6, 4, 6, 4)
            row_l.setSpacing(8)
            
            lbl = QLabel(val)
            lbl.setStyleSheet("font-weight: bold;")
            
            status_lbl = QLabel("")
            status_lbl.setStyleSheet("font-size: 11px;")
            
            btn_play = QPushButton("▶")
            btn_play.setToolTip(_tr("Tester"))
            btn_play.setStyleSheet(btn_style)
            btn_play.clicked.connect(lambda _, k=key: _play_sound_raw(k, self.w_sound_volume.value() / 100.0, self.w_theme.currentData()))
            
            btn_up = QPushButton("📁")
            btn_up.setToolTip(_tr("Charger"))
            btn_up.setStyleSheet(btn_style)
            btn_up.clicked.connect(lambda _, k=key: self._upload_custom_sound_row(k))
            
            btn_res = QPushButton("✕")
            btn_res.setToolTip(_tr("Réinitialiser"))
            btn_res.setStyleSheet(btn_style)
            btn_res.clicked.connect(lambda _, k=key: self._reset_custom_sound_row(k))
            
            row_l.addWidget(lbl, 1)
            row_l.addWidget(status_lbl)
            row_l.addWidget(btn_play)
            row_l.addWidget(btn_up)
            row_l.addWidget(btn_res)
            
            row_frame = QFrame()
            row_frame.setFrameShape(QFrame.Shape.StyledPanel)
            row_frame.setStyleSheet("QFrame { background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 4px; }")
            frame_l = QVBoxLayout(row_frame)
            frame_l.setContentsMargins(0, 0, 0, 0)
            frame_l.addWidget(row_w)
            
            scroll_snd_layout.addWidget(row_frame)
            
            self.sound_rows[key] = (status_lbl, btn_res)
            
        scroll_snd_layout.addStretch()
        scroll_snd.setWidget(scroll_snd_inner)
        f.addRow(scroll_snd)
        
        self._update_sound_statuses()

        return w

    def _tab_advanced(self):
        w = QWidget()
        f = QFormLayout(w)
        f.setSpacing(10)

        def int_spin(val, mn=0, mx=9999):
            s = QSpinBox(); s.setRange(mn, mx); s.setValue(val); return s

        self.w_early = int_spin(self.cfg.get("early_bird_hour", 7), 0, 12)
        self._form_row(f, "Heure Lève-Tôt (avant X h) :", self.w_early)
        self.w_night = int_spin(self.cfg.get("night_owl_hour", 23), 18, 24)
        self._form_row(f, "Heure Noctambule (après X h) :", self.w_night)
        self.w_speed_cards = int_spin(self.cfg.get("speed_demon_cards", 50), 10, 500)
        self._form_row(f, "Démon de Vitesse — Cartes :", self.w_speed_cards)
        self.w_speed_min = int_spin(self.cfg.get("speed_demon_minutes", 10), 1, 60)
        self._form_row(f, "Démon de Vitesse — Minutes :", self.w_speed_min)
        self.w_perf_bonus = int_spin(self.cfg.get("perfect_session_bonus", 50), 0, 9999)
        self._form_row(f, "XP Session Parfaite :", self.w_perf_bonus)

        self.w_enabled = QCheckBox(_tr("Activer Anki Nexus (décocher = interface Anki par défaut)"))
        self.w_enabled.setChecked(self.cfg.get("enabled", True))
        f.addRow("", self.w_enabled)

        return w

    def _collect(self) -> dict:
        return {
            "enabled": self.w_enabled.isChecked(),
            "language": self.w_lang.currentData(),
            "theme": self.w_theme.currentData(),
            "font_size": self.w_fontsize.currentData(),
            "card_style": self.w_cardstyle.currentData(),
            "animation_speed": self.w_animspd.currentData(),
            "background_pattern": self.w_bgpat.currentData(),
            "custom_background": self.w_bg_path.text().strip(),
            "background_opacity": self.w_bg_opacity.value() / 100.0,
            "background_blur": self.w_bg_blur.value(),
            "glow_effects": self.w_glow.isChecked(),
            "compact_mode": self.w_compact.isChecked(),
            "show_animations": self.w_anims.isChecked(),
            "xp_multiplier": self.w_mult.value(),
            "xp_per_again": self.w_xp_again.value(),
            "xp_per_hard": self.w_xp_hard.value(),
            "xp_per_good": self.w_xp_good.value(),
            "xp_per_easy": self.w_xp_easy.value(),
            "xp_per_new_card": self.w_xp_new.value(),
            "xp_streak_bonus": self.w_xp_streak.value(),
            "xp_goal_completion": self.w_xp_goal.value(),
            "coin_per_100xp": self.w_coin100.value(),
            "daily_goal_reviews": self.w_goal_rev.value(),
            "daily_goal_new": self.w_goal_new.value(),
            "show_streak": self.w_show_streak.isChecked(),
            "show_coins": self.w_show_coins.isChecked(),
            "show_level": self.w_show_lvl.isChecked(),
            "show_stats_panel": self.w_show_stats.isChecked(),
            "show_due_counts": self.w_show_due.isChecked(),
            "show_progress_rings": self.w_show_rings.isChecked(),
            "motivational_messages": self.w_motiv.isChecked(),
            "achievement_notifications": self.w_ach_notif.isChecked(),
            "avatar_type": self.w_avatar_type.currentData(),
            "avatar_emoji": self.w_avatar_emoji.text().strip() or "🧠",
            "avatar_image": self.w_avatar_path.text().strip(),
            "profile_name": self.w_pname.text().strip() or "Apprenti",
            "early_bird_hour": self.w_early.value(),
            "night_owl_hour": self.w_night.value(),
            "speed_demon_cards": self.w_speed_cards.value(),
            "speed_demon_minutes": self.w_speed_min.value(),
            "perfect_session_bonus": self.w_perf_bonus.value(),
            "sound_effects": self.w_sound_on.isChecked(),
            "sound_volume": self.w_sound_volume.value(),
            "sound_clicks": self.w_snd_click.isChecked(),
            "sound_nav": self.w_snd_nav.isChecked(),
            "sound_success": self.w_snd_success.isChecked(),
            "sound_coin": self.w_snd_coin.isChecked(),
            "sound_sync": self.w_snd_sync.isChecked(),
            "sound_popup": self.w_snd_popup.isChecked(),
            "show_heatmap": self.w_show_heatmap.isChecked(),
            "heatmap_forecast": self.w_heatmap_forecast.isChecked(),
            "heatmap_history_days": self.w_heatmap_hist.value(),
            "heatmap_forecast_days": self.w_heatmap_fcst.value(),
            "show_button_text": self.w_show_btn_text.isChecked(),
            "icon_border_radius": self.w_icon_radius.value(),
        }

    def _apply(self):
        avatar_type = self.w_avatar_type.currentData()
        avatar_image_path = self.w_avatar_path.text().strip()
        final_avatar_path = ""
        if avatar_type == "image" and avatar_image_path:
            p = Path(avatar_image_path)
            if p.exists() and p.is_file():
                dest_dir = ADDON_DIR / "user_bg"
                dest_dir.mkdir(parents=True, exist_ok=True)
                dest = dest_dir / f"avatar_custom{p.suffix.lower()}"
                if p.resolve() != dest.resolve():
                    try:
                        import shutil
                        shutil.copy(p, dest)
                    except Exception:
                        pass
                final_avatar_path = str(dest)
        self.w_avatar_path.setText(final_avatar_path)

        new_cfg = self._collect()
        mw.addonManager.writeConfig(__name__, new_cfg)
        try:
            _sync_user_backgrounds(new_cfg)
        except Exception:
            pass
        _force_visual_refresh()
        _invalidate_render_cache()
        mw.deckBrowser.show()

    def _accept(self):
        self._apply()
        self.accept()

    def _reset_data(self):
        reply = QMessageBox.question(
            self, _tr("Réinitialiser ?"),
            _tr("Voulez-vous vraiment supprimer toutes les données de gamification ?\n(XP, niveaux, succès, streak…)\n\nCette action est irréversible."),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes and gam_data:
            gam_data.data = gam_data._defaults()
            gam_data.save()
            tooltip(_tr("Données réinitialisées."), period=2000)
            mw.deckBrowser.show()

    def _tab_icons(self):
        w = QWidget()
        f = QFormLayout(w)
        f.setSpacing(10)
        
        # Text toggle
        self.w_show_btn_text = QCheckBox(_tr("Afficher le texte à côté des icônes"))
        self.w_show_btn_text.setChecked(self.cfg.get("show_button_text", True))
        f.addRow("", self.w_show_btn_text)
        
        # Border radius
        radius_wrap = QWidget()
        radius_layout = QHBoxLayout(radius_wrap)
        radius_layout.setContentsMargins(0, 0, 0, 0)
        
        self.w_icon_radius = QSlider(Qt.Orientation.Horizontal)
        self.w_icon_radius.setRange(0, 80)
        self.w_icon_radius.setValue(int(self.cfg.get("icon_border_radius", 8)))
        self.w_icon_radius.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.w_icon_radius.setTickInterval(10)
        
        self.w_icon_radius_lbl = QLabel(f"{self.w_icon_radius.value()} px")
        self.w_icon_radius_lbl.setMinimumWidth(48)
        
        def _on_radius_changed(v):
            self.w_icon_radius_lbl.setText(f"{v} px")
            self._update_icon_statuses()
            
        self.w_icon_radius.valueChanged.connect(_on_radius_changed)
        
        radius_layout.addWidget(self.w_icon_radius, 1)
        radius_layout.addWidget(self.w_icon_radius_lbl)
        f.addRow(_tr("Arrondi des icônes :"), radius_wrap)
        
        # --- Customization section ---
        self.w_ico_cust_hdr = QLabel(_tr("— Personnalisation du thème —"))
        f.addRow(self.w_ico_cust_hdr)
        
        # Legend for icon buttons
        ico_legend = QWidget()
        ico_legend_l = QHBoxLayout(ico_legend)
        ico_legend_l.setContentsMargins(5, 0, 5, 2)
        ico_legend_l.setSpacing(15)
        
        lbl_ico_up_desc = QLabel(f"<b>📁</b> {_tr('Charger (.png)')}")
        lbl_ico_up_desc.setStyleSheet("color: #888888; font-size: 11px;")
        lbl_ico_res_desc = QLabel(f"<b>✕</b> {_tr('Réinitialiser')}")
        lbl_ico_res_desc.setStyleSheet("color: #888888; font-size: 11px;")
        
        ico_legend_l.addWidget(lbl_ico_up_desc)
        ico_legend_l.addWidget(lbl_ico_res_desc)
        ico_legend_l.addStretch()
        f.addRow("", ico_legend)
        
        scroll_ico = QScrollArea()
        scroll_ico.setWidgetResizable(True)
        scroll_ico.setMinimumHeight(240)
        scroll_ico_inner = QWidget()
        scroll_ico_layout = QVBoxLayout(scroll_ico_inner)
        scroll_ico_layout.setSpacing(6)
        scroll_ico_layout.setContentsMargins(5, 5, 5, 5)
        
        self.icon_rows = {}  # key -> (status_lbl, preview_lbl, reset_btn)
        
        icons_list = [
            ("home", "Bouton Accueil (🏠)"),
            ("study", "Bouton Réviser (▶)"),
            ("add", "Bouton Ajouter (+)"),
            ("browse", "Bouton Parcourir (🔍)"),
            ("stats", "Bouton Statistiques (📊)"),
            ("sync", "Bouton Synchroniser (🔄)"),
            ("create", "Bouton Nouveau Deck (📁)"),
            ("achievements", "Bouton Succès (🏆)"),
            ("streak", "Icône Streak (🔥)"),
            ("coins", "Icône Pièces (🪙)"),
            ("xp", "Icône XP (⚡)"),
            ("settings", "Icône Réglages (⚙️)"),
        ]
        
        btn_style = (
            "QPushButton {"
            "  background: rgba(255, 255, 255, 0.08);"
            "  border: 1px solid rgba(255, 255, 255, 0.12);"
            "  border-radius: 4px;"
            "  color: #ffffff;"
            "  font-family: 'Segoe UI', Arial, sans-serif;"
            "  font-size: 11px;"
            "  font-weight: bold;"
            "  min-width: 24px;"
            "  max-width: 24px;"
            "  min-height: 24px;"
            "  max-height: 24px;"
            "  padding: 0px;"
            "  margin: 0px;"
            "}"
            "QPushButton:hover {"
            "  background: rgba(255, 255, 255, 0.16);"
            "  border: 1px solid rgba(255, 255, 255, 0.25);"
            "}"
            "QPushButton:pressed {"
            "  background: rgba(255, 255, 255, 0.03);"
            "}"
            "QPushButton:disabled {"
            "  background: rgba(255, 255, 255, 0.01);"
            "  border: 1px solid rgba(255, 255, 255, 0.03);"
            "  color: rgba(255, 255, 255, 0.15);"
            "}"
        )
        
        for key, val in icons_list:
            row_w = QWidget()
            row_l = QHBoxLayout(row_w)
            row_l.setContentsMargins(6, 4, 6, 4)
            row_l.setSpacing(8)
            
            lbl = QLabel(_tr(val))
            lbl.setStyleSheet("font-weight: bold;")
            
            status_lbl = QLabel("")
            status_lbl.setStyleSheet("font-size: 11px;")
            
            preview_lbl = QLabel()
            preview_lbl.setFixedSize(28, 28)
            preview_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            preview_lbl.setStyleSheet("border: 1px solid rgba(255,255,255,0.1); background: rgba(0,0,0,0.2); border-radius: 4px;")
            
            btn_up = QPushButton("📁")
            btn_up.setToolTip(_tr("Charger"))
            btn_up.setStyleSheet(btn_style)
            btn_up.clicked.connect(lambda _, k=key: self._upload_custom_icon_row(k))
            
            btn_res = QPushButton("✕")
            btn_res.setToolTip(_tr("Réinitialiser"))
            btn_res.setStyleSheet(btn_style)
            btn_res.clicked.connect(lambda _, k=key: self._reset_custom_icon_row(k))
            
            row_l.addWidget(lbl, 1)
            row_l.addWidget(status_lbl)
            row_l.addWidget(preview_lbl)
            row_l.addWidget(btn_up)
            row_l.addWidget(btn_res)
            
            row_frame = QFrame()
            row_frame.setFrameShape(QFrame.Shape.StyledPanel)
            row_frame.setStyleSheet("QFrame { background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 4px; }")
            frame_l = QVBoxLayout(row_frame)
            frame_l.setContentsMargins(0, 0, 0, 0)
            frame_l.addWidget(row_w)
            
            scroll_ico_layout.addWidget(row_frame)
            
            self.icon_rows[key] = (status_lbl, preview_lbl, btn_res)
            
        scroll_ico_layout.addStretch()
        scroll_ico.setWidget(scroll_ico_inner)
        f.addRow(scroll_ico)
        
        self._update_icon_statuses()
        return w

    def _on_theme_changed(self):
        try:
            self._update_sound_statuses()
        except AttributeError:
            pass
        try:
            self._update_icon_statuses()
        except AttributeError:
            pass

    def _update_sound_statuses(self):
        theme = self.w_theme.currentData()
        cust_hdr_translated = _tr("— Personnalisation du thème —").replace(" —", f" ({theme}) —")
        self.w_snd_cust_hdr.setText(cust_hdr_translated)
        for key, (status_lbl, btn_res) in self.sound_rows.items():
            p_wav = ADDON_DIR / "sounds" / theme / f"{key}.wav"
            p_mp3 = ADDON_DIR / "sounds" / theme / f"{key}.mp3"
            if p_wav.exists() or p_mp3.exists():
                status_lbl.setText(_tr("Perso"))
                status_lbl.setStyleSheet("font-weight: bold; color: #4caf50;")
                btn_res.setEnabled(True)
            else:
                status_lbl.setText(_tr("Défaut"))
                status_lbl.setStyleSheet("color: #888888;")
                btn_res.setEnabled(False)

    def _upload_custom_sound_row(self, key):
        path, _ = QFileDialog.getOpenFileName(
            self, _tr("Choisir un fichier son (.wav, .mp3)"), "",
            "Fichiers son (*.wav *.mp3)"
        )
        if path:
            try:
                import shutil
                theme = self.w_theme.currentData()
                sound_dir = ADDON_DIR / "sounds" / theme
                sound_dir.mkdir(parents=True, exist_ok=True)
                ext = Path(path).suffix.lower()
                dest = sound_dir / f"{key}{ext}"
                
                # Delete any old sound format with the same key to avoid conflict
                alt_ext = ".wav" if ext == ".mp3" else ".mp3"
                alt_dest = sound_dir / f"{key}{alt_ext}"
                if alt_dest.exists():
                    try:
                        alt_dest.unlink()
                    except Exception:
                        pass
                
                shutil.copy(path, dest)
                
                global _volume_cache
                _volume_cache = {k: v for k, v in _volume_cache.items() if k[0] != key}
                
                self._update_sound_statuses()
                tooltip(_tr("Son personnalisé importé avec succès !"), period=2000)
            except Exception as e:
                QMessageBox.critical(self, _tr("Erreur"), _tr("Impossible d'importer le son :") + f" {e}")

    def _reset_custom_sound_row(self, key):
        theme = self.w_theme.currentData()
        try:
            p_wav = ADDON_DIR / "sounds" / theme / f"{key}.wav"
            if p_wav.exists():
                p_wav.unlink()
            p_mp3 = ADDON_DIR / "sounds" / theme / f"{key}.mp3"
            if p_mp3.exists():
                p_mp3.unlink()
            
            global _volume_cache
            _volume_cache = {k: v for k, v in _volume_cache.items() if k[0] != key}
            
            self._update_sound_statuses()
            tooltip(_tr("Son réinitialisé par défaut."), period=2000)
        except Exception as e:
            QMessageBox.critical(self, _tr("Erreur"), _tr("Impossible de réinitialiser le son :") + f" {e}")

    def _update_icon_statuses(self):
        theme = self.w_theme.currentData()
        cust_hdr_translated = _tr("— Personnalisation du thème —").replace(" —", f" ({theme}) —")
        self.w_ico_cust_hdr.setText(cust_hdr_translated)
        
        for key, (status_lbl, preview_lbl, btn_res) in self.icon_rows.items():
            p = ADDON_DIR / "icons" / theme / f"{key}.png"
            is_custom = p.exists() and p.is_file()
            if not is_custom:
                if key == "create":
                    p = ADDON_DIR / "icons" / theme / "new_deck.png"
                    is_custom = p.exists() and p.is_file()
                elif key == "achievements":
                    p = ADDON_DIR / "icons" / theme / "achievments.png"
                    is_custom = p.exists() and p.is_file()
                    
            if is_custom:
                status_lbl.setText(_tr("Perso"))
                status_lbl.setStyleSheet("font-weight: bold; color: #4caf50;")
                btn_res.setEnabled(True)
            else:
                status_lbl.setText(_tr("Défaut"))
                status_lbl.setStyleSheet("color: #888888;")
                btn_res.setEnabled(theme != "default")
                
            self._render_icon_preview_row(key, preview_lbl)

    def _render_icon_preview_row(self, key, preview_lbl):
        from PyQt6.QtGui import QPixmap, QPainter, QPainterPath
        theme = self.w_theme.currentData()
        
        p = ADDON_DIR / "icons" / theme / f"{key}.png"
        if not (p.exists() and p.is_file()):
            if key == "create":
                p = ADDON_DIR / "icons" / theme / "new_deck.png"
            elif key == "achievements":
                p = ADDON_DIR / "icons" / theme / "achievments.png"
                
        if not (p.exists() and p.is_file()):
            p = ADDON_DIR / "icons" / "default" / f"{key}.svg"
            if not (p.exists() and p.is_file()):
                if key == "create":
                    p = ADDON_DIR / "icons" / "default" / "new_deck.svg"
                elif key == "achievements":
                    p = ADDON_DIR / "icons" / "default" / "achievments.svg"
                    
            if not (p.exists() and p.is_file()):
                p = ADDON_DIR / "icons" / "default" / f"{key}.png"
                if not (p.exists() and p.is_file()):
                    if key == "create":
                        p = ADDON_DIR / "icons" / "default" / "new_deck.png"
                    elif key == "achievements":
                        p = ADDON_DIR / "icons" / "default" / "achievments.png"

        if p.exists() and p.is_file():
            is_svg = p.suffix.lower() == ".svg"
            
            if is_svg:
                text_color = "#ffffff"
                if theme in THEMES:
                    text_color = THEMES[theme].get("text", "#ffffff")
                
                try:
                    with open(p, "r", encoding="utf-8") as f:
                        svg_content = f.read()
                    
                    svg_content = svg_content.replace("#000000", text_color).replace("#000000".upper(), text_color).replace("#000", text_color)
                    
                    from PyQt6.QtSvg import QSvgRenderer
                    from PyQt6.QtCore import QByteArray, QRectF
                    
                    renderer = QSvgRenderer(QByteArray(svg_content.encode("utf-8")))
                    rounded = QPixmap(24, 24)
                    rounded.fill(Qt.GlobalColor.transparent)
                    
                    painter = QPainter(rounded)
                    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                    
                    radius = int(self.w_icon_radius.value() * 24 / 160)
                    path = QPainterPath()
                    path.addRoundedRect(0, 0, 24, 24, radius, radius)
                    painter.setClipPath(path)
                    
                    renderer.render(painter, QRectF(0, 0, 24, 24))
                    painter.end()
                    
                    preview_lbl.setPixmap(rounded)
                    preview_lbl.setText("")
                    return
                except Exception:
                    pass
            else:
                pix = QPixmap(str(p))
                if not pix.isNull():
                    pix = pix.scaled(24, 24, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                    radius = int(self.w_icon_radius.value() * 24 / 160)
                    rounded = QPixmap(24, 24)
                    rounded.fill(Qt.GlobalColor.transparent)
                    
                    painter = QPainter(rounded)
                    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                    path = QPainterPath()
                    path.addRoundedRect(0, 0, 24, 24, radius, radius)
                    painter.setClipPath(path)
                    painter.drawPixmap(0, 0, pix)
                    painter.end()
                    
                    preview_lbl.setPixmap(rounded)
                    preview_lbl.setText("")
                    return
                    
        emoji = {"home": "🏠", "study": "▶", "add": "+", "browse": "🔍", "stats": "📊", "sync": "🔄", "create": "📁", "achievements": "🏆", "streak": "🔥", "coins": "🪙", "xp": "⚡", "settings": "⚙️"}.get(key, "")
        preview_lbl.setPixmap(QPixmap())
        preview_lbl.setText(emoji)
        preview_lbl.setStyleSheet("font-size: 14px; text-align: center; border: 1px solid rgba(255,255,255,0.1); background: rgba(0,0,0,0.2); border-radius: 4px;")

    def _upload_custom_icon_row(self, key):
        path, _ = QFileDialog.getOpenFileName(
            self, _tr("Choisir une icône"), "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)"
        )
        if path:
            try:
                from PyQt6.QtGui import QImage
                img = QImage(path)
                if img.isNull():
                    raise Exception(_tr("Format d'image non supporté ou corrompu."))
                    
                if img.width() > 160 or img.height() > 160:
                    img = img.scaled(160, 160, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                    
                theme = self.w_theme.currentData()
                icon_dir = ADDON_DIR / "icons" / theme
                icon_dir.mkdir(parents=True, exist_ok=True)
                dest = icon_dir / f"{key}.png"
                
                if not img.save(str(dest), "PNG"):
                    raise Exception(_tr("Échec de l'enregistrement du fichier image."))
                    
                global _icon_url_cache
                _icon_url_cache = {k: v for k, v in _icon_url_cache.items() if not k[0].endswith(f"{key}.png")}
                
                self._update_icon_statuses()
                tooltip(_tr("Icône importée et redimensionnée à 160x160 max !"), period=2000)
            except Exception as e:
                QMessageBox.critical(self, _tr("Erreur"), _tr("Impossible d'importer l'icône :") + f" {e}")

    def _reset_custom_icon_row(self, key):
        theme = self.w_theme.currentData()
        try:
            names = [f"{key}.png"]
            if key == "create":
                names.append("new_deck.png")
            elif key == "achievements":
                names.append("achievments.png")
                
            for name in names:
                dest = ADDON_DIR / "icons" / theme / name
                if dest.exists() and dest.is_file():
                    dest.unlink()
                    
            global _icon_url_cache
            _icon_url_cache = {k: v for k, v in _icon_url_cache.items() if not any(k[0].endswith(n) for n in names)}
            
            self._update_icon_statuses()
            tooltip(_tr("Icône réinitialisée."), period=2000)
        except Exception as e:
            QMessageBox.critical(self, _tr("Erreur"), _tr("Impossible de réinitialiser l'icône :") + f" {e}")


# ═══════════════════════════════════════════════════════════
# BOÎTE DE DIALOGUE SUCCÈS
# ═══════════════════════════════════════════════════════════

class _AchievementsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent or mw)
        self.setWindowTitle(_tr("🏆 Succès — Anki Nexus"))
        self.setMinimumSize(560, 620)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        unlocked = set(gam_data.data.get("achievements", [])) if gam_data else set()

        hdr = QLabel(f"🏆  {_tr('Succès')}  —  {len(unlocked)}/{len(ACHIEVEMENTS)} {_tr('débloqués')}")
        hdr.setStyleSheet("font-size:16px;font-weight:bold;padding:6px 0")
        layout.addWidget(hdr)

        tabs = QTabWidget()
        layout.addWidget(tabs)

        cats = {"general": f"🎖 {_tr('Général')}", "streak": f"🔥 {_tr('Streaks')}", "level": f"⭐ {_tr('Niveaux')}",
                "special": f"✨ {_tr('Spéciaux')}", "goal": f"🎯 {_tr('Objectifs')}"}

        for cat_id, cat_label in cats.items():
            cat_achs = [a for a in ACHIEVEMENTS if a.get("cat") == cat_id]
            tab = QWidget()
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            inner = QWidget()
            vbox = QVBoxLayout(inner)
            vbox.setSpacing(6)

            for ach in cat_achs:
                is_done = ach["id"] in unlocked
                row = QFrame()
                row.setFrameShape(QFrame.Shape.StyledPanel)
                row.setStyleSheet(
                    f"background:{'#1a2a1a' if is_done else '#1a1a1a'};border-radius:8px;"
                    f"border:1px solid {'#00B894' if is_done else '#333'};padding:2px"
                )
                hl = QHBoxLayout(row)
                hl.setContentsMargins(10, 8, 10, 8)

                ico = QLabel(ach["icon"])
                ico.setStyleSheet("font-size:24px;min-width:32px")
                hl.addWidget(ico)

                info_w = QWidget()
                info_l = QVBoxLayout(info_w)
                info_l.setContentsMargins(0,0,0,0)
                info_l.setSpacing(2)

                name_lbl = QLabel(_tr(ach["name"]))
                name_lbl.setStyleSheet(f"font-weight:bold;font-size:13px;color:{'#55EFC4' if is_done else '#ddd'}")
                desc_lbl = QLabel(_tr(ach["desc"]))
                desc_lbl.setStyleSheet("font-size:11px;color:#888")
                info_l.addWidget(name_lbl)
                info_l.addWidget(desc_lbl)
                hl.addWidget(info_w, 1)

                xp_lbl = QLabel(f"+{ach['xp']} XP")
                xp_lbl.setStyleSheet(f"font-size:12px;font-weight:bold;color:{'#FDCB6E' if is_done else '#555'}")
                hl.addWidget(xp_lbl)

                status = QLabel("✓" if is_done else "🔒")
                status.setStyleSheet(f"font-size:16px;color:{'#00B894' if is_done else '#555'}")
                hl.addWidget(status)

                vbox.addWidget(row)

            vbox.addStretch()
            scroll.setWidget(inner)
            tab_layout = QVBoxLayout(tab)
            tab_layout.addWidget(scroll)
            tabs.addTab(tab, cat_label)

        close_btn = QPushButton(_tr("Fermer"))
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)


def _show_settings():
    dlg = _SettingsDialog(mw)
    dlg.exec()


def _show_achievements():
    dlg = _AchievementsDialog(mw)
    dlg.exec()


# ═══════════════════════════════════════════════════════════
# INITIALISATION
# ═══════════════════════════════════════════════════════════

def _on_profile_open():
    global gam_data, _nav_path, _last_xp_animation_trigger
    _nav_path = []  # reset nav state for new profile
    _last_xp_animation_trigger = _nx_time.time()  # reset XP bar animation trigger
    _invalidate_render_cache()
    _force_visual_refresh()
    try:
        profile_dir = Path(mw.pm.profileFolder())
        data_path = profile_dir / "anki_nexus_data.json"
        gam_data = GamificationData(data_path)
    except Exception:
        gam_data = GamificationData(None)
    # Refresh after profile fully loads (give Anki time to set state)
    QTimer.singleShot(50, _refresh_deck_browser)


def _refresh_deck_browser():
    """Force Nexus to render now — used after profile load / sync."""
    try:
        if mw.state == "deckBrowser" and mw.col:
            mw.deckBrowser.show()
    except Exception:
        pass


def _on_sync_finished():
    _invalidate_render_cache()
    _play_sound("sync_done")
    QTimer.singleShot(100, _refresh_deck_browser)


def _on_profile_close():
    if gam_data:
        gam_data.save()


gui_hooks.profile_did_open.append(_on_profile_open)
gui_hooks.profile_will_close.append(_on_profile_close)
gui_hooks.reviewer_did_answer_card.append(_on_answer)

try:
    gui_hooks.reviewer_will_init.append(_on_reviewer_shown)
except AttributeError:
    pass

try:
    gui_hooks.reviewer_will_end.append(_on_reviewer_end)
except AttributeError:
    pass

# Reviewer theme is injected only at reviewer start (the bottom.web survives
# between cards). Re-injecting on every flip was a major source of latency.

# Combined state-change handler: inject reviewer theme and mark the bottom
# bar dirty when leaving deckBrowser.  We intentionally do NOT call
# _refresh_deck_browser here — Anki's own moveToState already calls
# DeckBrowser.show() (our patched version), so a second show() via
# QTimer.singleShot was causing a double page-load that killed in-flight
# clicks (the user had to click twice before buttons responded).
try:
    def _on_state_did_change(new_state, old_state):
        global _bottom_dirty, _pomo_dismissed
        if new_state == "review":
            _pomo_dismissed = False  # Reset dismissed state on new review session
            QTimer.singleShot(50, _inject_reviewer_theme)
            _show_pomodoro_widget()
        else:
            _hide_pomodoro_widget()

        if new_state == "deckBrowser" and old_state != "deckBrowser":
            # Mark dirty so the Nexus bottom bar overwrites whatever the
            # previous screen left.  The actual repaint will happen in
            # _custom_deck_browser_show, which Anki is about to call.
            _bottom_dirty = True
    gui_hooks.state_did_change.append(_on_state_did_change)
except AttributeError:
    pass

# Refresh after sync (collection may have been reloaded)
try:
    gui_hooks.sync_did_finish.append(_on_sync_finished)
except AttributeError:
    pass

# Refresh after collection is loaded
try:
    def _on_col_did_load(col):
        _invalidate_render_cache()
        QTimer.singleShot(50, _refresh_deck_browser)
    gui_hooks.collection_did_load.append(_on_col_did_load)
except AttributeError:
    pass

_nx_settings_action = None
_nx_achievements_action = None

# Menu item in Tools
def _add_menu():
    global _nx_settings_action, _nx_achievements_action
    _nx_settings_action = QAction(_tr("Anki Nexus — Paramètres"), mw)
    _nx_settings_action.triggered.connect(_show_settings)
    mw.form.menuTools.addAction(_nx_settings_action)

    _nx_achievements_action = QAction(_tr("Anki Nexus — Succès"), mw)
    _nx_achievements_action.triggered.connect(_show_achievements)
    mw.form.menuTools.addAction(_nx_achievements_action)

gui_hooks.main_window_did_init.append(_add_menu)

# Patch DeckBrowser at import time so it's active for the very first show()
# gam_data is loaded lazily inside _custom_deck_browser_show
_orig_deck_browser_show = DeckBrowser.show
DeckBrowser.show = _custom_deck_browser_show

# Patch refresh() too so post-action redraws (create/rename/delete deck, sync, etc.)
# also go through Nexus instead of falling back to Anki's native renderer.
try:
    _orig_deck_browser_refresh = DeckBrowser.refresh

    def _custom_deck_browser_refresh(self):
        try:
            _custom_deck_browser_show(self)
        except Exception:
            _orig_deck_browser_refresh(self)

    DeckBrowser.refresh = _custom_deck_browser_refresh
except AttributeError:
    pass

# Patch _renderPage if it exists — some Anki versions call this directly
try:
    _orig_render_page = DeckBrowser._renderPage

    def _custom_render_page(self):
        try:
            _custom_deck_browser_show(self)
        except Exception:
            _orig_render_page(self)

    DeckBrowser._renderPage = _custom_render_page
except AttributeError:
    pass


# ═══════════════════════════════════════════════════════════
# GESTION DU FOCUS AUTOMATIQUE (RÉFOCALISATION)
# ═══════════════════════════════════════════════════════════

try:
    from aqt.qt import QEvent, QObject, QTimer

    class NexusFocusFilter(QObject):
        """
        Filtre d'événements pour le widget principal de l'application Anki.
        Détecte l'activation de la fenêtre par le système d'exploitation et
        force la focalisation sur le WebView principal de révision ou de deck browser.
        Évite ainsi le bug classique où l'utilisateur doit cliquer deux fois
        (une fois pour activer la fenêtre, une fois pour interagir).
        """
        def eventFilter(self, obj, event):
            try:
                # Compatibilité PyQt5 / PyQt6
                try:
                    target_type = QEvent.Type.WindowActivate
                except AttributeError:
                    target_type = QEvent.WindowActivate

                if event.type() == target_type:
                    # La fenêtre vient d'être activée, refocus après un court délai
                    # pour laisser l'OS/Qt stabiliser l'état des widgets.
                    QTimer.singleShot(100, self.refocus)
            except Exception:
                pass
            return False

        def refocus(self):
            try:
                if mw.state in ("deckBrowser", "review", "overview"):
                    mw.web.setFocus()
            except Exception:
                pass

    # Installation du filtre de focus sur la fenêtre principale mw
    _focus_filter = NexusFocusFilter(mw)
    mw.installEventFilter(_focus_filter)
except Exception:
    pass


# ═══════════════════════════════════════════════════════════
# WIDGET NATIVE POMODORO (PyQt floating HUD)
# ═══════════════════════════════════════════════════════════

_pomo_widget = None
_pomo_pos = None
_pomo_dismissed = False

class NexusPomodoroWidget(QWidget):
    def __init__(self, parent=None):
        # Pass mw as parent so it floats over Anki but stays parented/anchored to it
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Dragging state
        self._drag_pos = None
        
        # State variables
        self.mode = "focus"  # "focus" or "break"
        self.running = False
        self.remaining = 25 * 60
        self.focus_min = 25
        self.break_min = 5
        self.completed = 0
        
        # Setup QTimer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.setInterval(1000)
        
        self.init_ui()
        self.load_durations()
        self.update_ui()

    def init_ui(self):
        self.setFixedSize(170, 115)
        
        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Container frame
        self.container = QFrame(self)
        self.container.setObjectName("pomo_container")
        
        # Container layout
        c_layout = QVBoxLayout(self.container)
        c_layout.setContentsMargins(12, 8, 12, 8)
        c_layout.setSpacing(4)
        
        # Header (State + Close)
        h_layout = QHBoxLayout()
        h_layout.setContentsMargins(0, 0, 0, 0)
        
        self.lbl_state = QLabel(self.container)
        self.lbl_state.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        
        self.btn_close = QPushButton("×", self.container)
        self.btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_close.clicked.connect(self.close_widget)
        
        h_layout.addWidget(self.lbl_state)
        h_layout.addStretch()
        h_layout.addWidget(self.btn_close)
        
        # Timer display
        self.lbl_display = QLabel("25:00", self.container)
        self.lbl_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Stats display
        self.lbl_stats = QLabel(self.container)
        self.lbl_stats.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Controls (Toggle + Reset)
        ctrl_layout = QHBoxLayout()
        ctrl_layout.setContentsMargins(0, 2, 0, 0)
        ctrl_layout.setSpacing(8)
        
        self.btn_toggle = QPushButton(self.container)
        self.btn_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_toggle.clicked.connect(self.toggle_timer)
        
        self.btn_reset = QPushButton("↻", self.container)
        self.btn_reset.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_reset.clicked.connect(self.reset_timer)
        
        ctrl_layout.addWidget(self.btn_toggle)
        ctrl_layout.addWidget(self.btn_reset)
        
        c_layout.addLayout(h_layout)
        c_layout.addWidget(self.lbl_display)
        c_layout.addWidget(self.lbl_stats)
        c_layout.addLayout(ctrl_layout)
        
        layout.addWidget(self.container)

    def load_durations(self):
        if gam_data:
            pomo = gam_data.data.get("pomodoro", {})
            self.focus_min = int(pomo.get("focus_min", 25))
            self.break_min = int(pomo.get("break_min", 5))
            self.completed = int(pomo.get("completed_today", 0))
            
            today_iso = date.today().isoformat()
            if pomo.get("last_date") != today_iso:
                self.completed = 0
                pomo["completed_today"] = 0
                pomo["last_date"] = today_iso
                gam_data.save()
        else:
            self.focus_min = 25
            self.break_min = 5
            self.completed = 0
            
        if not self.running:
            if self.mode == "focus":
                self.remaining = self.focus_min * 60
            else:
                self.remaining = self.break_min * 60

    def toggle_timer(self):
        self.running = not self.running
        if self.running:
            self.timer.start()
            _play_sound("click")
        else:
            self.timer.stop()
            _play_sound("click")
        self.update_ui()

    def reset_timer(self):
        self.running = False
        self.timer.stop()
        self.mode = "focus"
        self.load_durations()
        _play_sound("click")
        self.update_ui()

    def close_widget(self):
        global _pomo_dismissed
        _pomo_dismissed = True
        self.hide()
        _play_sound("click")

    def tick(self):
        if not self.running:
            return
        self.remaining -= 1
        if self.remaining <= 0:
            self.running = False
            self.timer.stop()
            
            if self.mode == "focus":
                self.completed += 1
                if gam_data:
                    today_iso = date.today().isoformat()
                    pomo = gam_data.data.setdefault("pomodoro", {"focus_min": 25, "break_min": 5, "completed_today": 0, "last_date": None})
                    pomo["completed_today"] = self.completed
                    pomo["last_date"] = today_iso
                    gam_data.save()
                
                _play_sound("success")
                tooltip(f'<b>🍅 {_tr("Pomodoro")} {_tr("Terminé")}!</b><br>{self.completed} {_tr("session(s)")} {_tr("Aujourd\'hui")}', period=2500)
                
                # Switch to break mode
                self.mode = "break"
                self.remaining = self.break_min * 60
                self.running = True
                self.timer.start()
            else:
                # Switch back to focus mode
                self.mode = "focus"
                self.remaining = self.focus_min * 60
                _play_sound("success")
                tooltip(f'<b>☕ {_tr("Pause")} {_tr("Terminé")}!</b><br>{_tr("Prêt")} ?', period=2500)
                
            if mw.state == "deckBrowser":
                _refresh_deck_browser()
                
        self.update_ui()

    def update_ui(self):
        # Format time
        m = self.remaining // 60
        s = self.remaining % 60
        self.lbl_display.setText(f"{m:02d}:{s:02d}")
        
        # Update state label
        if self.mode == "focus":
            state_text = f"🎯 {_tr('Focus')}" if self.running else f"🍅 {_tr('Prêt')}"
        else:
            state_text = f"☕ {_tr('Pause')}"
        self.lbl_state.setText(state_text)
        
        # Update toggle button text
        if self.running:
            self.btn_toggle.setText(f"⏸ {_tr('Pause')}")
        else:
            self.btn_toggle.setText(f"▶ {_tr('Démarrer')}")
            
        # Update stats label
        self.lbl_stats.setText(f"🍅 {self.completed} {_tr('session(s)')}")
        
        self.update_theme_style()

    def update_theme_style(self):
        cfg = mw.addonManager.getConfig(__name__) or {}
        theme_key = cfg.get("theme", "cyberpunk")
        t = THEMES.get(theme_key, THEMES["cyberpunk"])
        
        primary_color = t.get("primary", "#7ed321")
        bg_card = t.get("bg_card", "#1e1e1e")
        text_color = t.get("text", "#ffffff")
        text_dim = t.get("text_dim", "#aaaaaa")
        success_color = t.get("success", "#2ecc71")
        danger_color = t.get("danger", "#e74c3c")
        
        # Build glassy, transparent stylesheet using HSL adaptation
        bg_rgba = self.hex_to_rgba(bg_card, 0.85)
        border_rgba = self.hex_to_rgba(primary_color, 0.3)
        
        self.container.setStyleSheet(f"""
            QFrame#pomo_container {{
                background-color: {bg_rgba};
                border: 1px solid {border_rgba};
                border-radius: 16px;
            }}
        """)
        
        # Color of display timer changes depending on mode
        timer_color = primary_color if self.mode == "focus" else success_color
        self.lbl_display.setStyleSheet(f"""
            font-size: 28px;
            font-weight: bold;
            color: {timer_color};
            background: transparent;
            font-family: 'Segoe UI', 'Outfit', 'Inter', sans-serif;
        """)
        
        self.lbl_state.setStyleSheet(f"""
            font-size: 11px;
            font-weight: bold;
            color: {text_color};
            background: transparent;
            font-family: 'Segoe UI', 'Outfit', 'Inter', sans-serif;
            text-transform: uppercase;
        """)
        
        self.lbl_stats.setStyleSheet(f"""
            font-size: 10px;
            color: {text_dim};
            background: transparent;
            font-family: 'Segoe UI', sans-serif;
        """)
        
        self.btn_close.setStyleSheet(f"""
            QPushButton {{
                border: none;
                border-radius: 8px;
                color: {text_dim};
                background: transparent;
                font-size: 14px;
                font-weight: bold;
                max-width: 18px;
                max-height: 18px;
                min-width: 18px;
                min-height: 18px;
            }}
            QPushButton:hover {{
                color: {danger_color};
                background-color: rgba(255,255,255,0.08);
            }}
        """)
        
        self.btn_toggle.setStyleSheet(f"""
            QPushButton {{
                background-color: {primary_color};
                color: #ffffff;
                border: none;
                border-radius: 10px;
                padding: 5px 10px;
                font-size: 11px;
                font-weight: bold;
                font-family: 'Segoe UI', sans-serif;
                min-width: 75px;
            }}
            QPushButton:hover {{
                background-color: {self.adjust_brightness(primary_color, 1.15)};
            }}
            QPushButton:pressed {{
                background-color: {self.adjust_brightness(primary_color, 0.85)};
            }}
        """)
        
        self.btn_reset.setStyleSheet(f"""
            QPushButton {{
                background-color: rgba(255, 255, 255, 0.05);
                color: {text_color};
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 10px;
                padding: 5px;
                font-size: 11px;
                min-width: 22px;
                min-height: 22px;
                max-height: 22px;
            }}
            QPushButton:hover {{
                background-color: rgba(255, 255, 255, 0.1);
                border-color: {primary_color};
            }}
        """)

    def hex_to_rgba(self, hex_color: str, alpha: float) -> str:
        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 3:
            hex_color = ''.join(c * 2 for c in hex_color)
        try:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            return f"rgba({r}, {g}, {b}, {alpha})"
        except ValueError:
            return f"rgba(30, 30, 30, {alpha})"
            
    def adjust_brightness(self, hex_color: str, factor: float) -> str:
        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 3:
            hex_color = ''.join(c * 2 for c in hex_color)
        try:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            r = min(255, max(0, int(r * factor)))
            g = min(255, max(0, int(g * factor)))
            b = min(255, max(0, int(b * factor)))
            return f"#{r:02x}{g:02x}{b:02x}"
        except ValueError:
            return "#7ed321"

    # Mouse dragging functionality
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            child = self.childAt(event.pos())
            if child and isinstance(child, QPushButton):
                return
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self._drag_pos is not None:
            new_pos = event.globalPosition().toPoint() - self._drag_pos
            self.move(new_pos)
            global _pomo_pos
            _pomo_pos = new_pos
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None


def _show_pomodoro_widget():
    global _pomo_widget, _pomo_pos, _pomo_dismissed
    cfg = mw.addonManager.getConfig(__name__) or {}
    if not cfg.get("show_pomodoro", True):
        _hide_pomodoro_widget()
        return

    if _pomo_dismissed:
        return

    if _pomo_widget is None:
        _pomo_widget = NexusPomodoroWidget(mw)
    
    _pomo_widget.update_theme_style()
    _pomo_widget.load_durations()
    _pomo_widget.update_ui()
    
    # Position
    if _pomo_pos is not None:
        _pomo_widget.move(_pomo_pos)
    else:
        screen = mw.screen().geometry()
        x = screen.width() - _pomo_widget.width() - 40
        y = (screen.height() - _pomo_widget.height()) // 2
        _pomo_pos = QPoint(x, y)
        _pomo_widget.move(_pomo_pos)
        
    _pomo_widget.show()


def _hide_pomodoro_widget():
    global _pomo_widget
    if _pomo_widget is not None:
        _pomo_widget.hide()


