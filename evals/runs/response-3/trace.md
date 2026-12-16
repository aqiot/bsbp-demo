1. Read prompts/response.md
1. Read task.md
1. Read sources/method.md
1. Read demo-data/clients.json
1. Read memory/semantic/statuses.md
1. Glob {memory,sources,skills}/**/*
2. Read memory/semantic/glossary.md
2. Read memory/episodic/2026-03-restriction-in-log.md
2. Read sources/screen.json
2. Glob out/*
3. Read skills/dto/SKILL.md
3. Read skills/spec/SKILL.md
3. Read skills/checklist/SKILL.md
4. Write out/response.json
5. Bash python3 -m json.tool out/response.json > /dev/null && echo "Valid JSON"
