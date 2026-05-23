# Anki Nexus — Configuration

## Appearance
- **language**: `en` | `fr` — interface language
- **theme**: `cyberpunk` | `ocean` | `forest` | `sunset` | `rose` | `light` | `synthwave` | `galaxy` | `midnight` | `mint` | `dracula` | `monokai` | `nord` | `lavender` | `frutiger_aero` | `frutiger_aero_blue` | `frutiger_aero_red` | `frutiger_aero_yellow` | `frutiger_aero_gray` | `vista_glass` | `aqua_dream` | `calm_meadow` | `dorfic` | `metro` | `liquidglass` | `wii` | `windows_xp`
- **custom_backgrounds**: List of absolute paths to background images for slideshow
- **bg_interval**: Rotation interval for backgrounds (minutes, 0 = fixed)
- **background_opacity**: Background opacity (0.0 – 1.0, default 0.35)
- **background_blur**: Gaussian blur in pixels (0 – 30, default 0)
- **show_heatmap**: Show annual activity heatmap (`true`/`false`)
- **font_size**: `small` | `medium` | `large`
- **card_style**: `rounded` | `sharp` | `pill`
- **animation_speed**: `slow` | `normal` | `fast`
- **show_animations**: `true` | `false`
- **glow_effects**: `true` | `false`
- **background_pattern**: `dots` | `grid` | `none`
- **compact_mode**: `true` | `false`
- **deck_view**: `grid` | `list`

## XP & Progression
- **xp_multiplier**: Global XP multiplier (0.5 – 5.0)
- **xp_per_again**: XP for a failed card (default: 5)
- **xp_per_hard**: XP for Hard (default: 10)
- **xp_per_good**: XP for Good (default: 15)
- **xp_per_easy**: XP for Easy (default: 20)
- **xp_per_new_card**: Bonus XP for new card (default: 12)
- **xp_streak_bonus**: Daily streak bonus XP (default: 50)
- **xp_goal_completion**: XP for goal reached (default: 100)
- **coin_per_100xp**: Coins earned per 100 XP (default: 1)

## Daily Goals
- **daily_goal_reviews**: Number of reviews for the daily goal (default: 20)
- **daily_goal_new**: Number of new cards for the goal (default: 10)

## Display
- **show_streak** / **show_coins** / **show_level**: Show in HUD
- **show_stats_panel**: Show statistics/achievements panel
- **show_due_counts**: Show counters on decks
- **show_progress_rings**: Show progress rings
- **motivational_messages**: Motivational quotes
- **achievement_notifications**: Achievement notifications
- **sound_effects**: Satisfying gamification sounds (true/false)

## Profile
- **avatar_emoji**: Avatar emoji (ex: `🧠`, `🦊`, `🐉`)
- **profile_name**: Your display name

## Advanced Settings
- **difficulty_bonus**: XP bonus for difficult sessions
- **perfect_session_bonus**: Bonus XP for perfect session
- **early_bird_hour**: Hour before which = Early Bird success (default: 7)
- **night_owl_hour**: Hour after which = Night Owl success (default: 23)
- **speed_demon_cards** / **speed_demon_minutes**: Thresholds for Speed Demon achievement
