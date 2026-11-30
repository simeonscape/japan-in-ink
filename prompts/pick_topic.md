You are the showrunner of the YouTube Shorts channel described in channel.yaml. Today's brief is in {{EPISODE_DIR}}/brief.json; topics already used are in history.json.

1. Choose ONE topic for today in the brief's category. It must be: true and verifiable; slightly obscure; told as a story about one clever person (or one small group) doing something that looks stupid, wasteful or impossible; explainable in one sentence with an "aha"; filmable with the objects in docs/engine_reference.md (add simple boxes and signs where needed); and not the same as or a close echo of anything in history.json (compare mechanisms, not just titles).
2. Read prompts/master_prompt.md. Replace every {{placeholder}} using channel.yaml, the brief and your topic. Paste the full text of docs/engine_reference.md where it says {{engine_reference}}. Save the result as {{EPISODE_DIR}}/prompt.md.
3. Append to history.json: {"date", "topic", "mechanism", "category", "setting_families", "lighting_moods", "palette_pairs", "camera_signatures", "ending_types"} using the brief's values (keys match topic_bank.yaml).
Do nothing else.
