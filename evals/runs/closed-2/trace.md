1. Read prompts/response.md
1. Read task.md
1. Read sources/method.md
1. Read sources/screen.json
1. Read demo-data/clients.json
1. Glob memory/**/*
1. Glob skills/**/*
2. Read memory/semantic/glossary.md
2. Read memory/episodic/2026-03-restriction-in-log.md
2. Read README.md
2. Read web/app.js
2. Read .gitignore
2. Glob **/*status*
3. Read skills/spec/SKILL.md
3. Read skills/dto/SKILL.md
3. Read skills/checklist/SKILL.md
3. Glob out/*
3. Bash ls -la . memory memory/semantic memory/episodic out sources demo-data prompts
4. Read prompts/spec.md
4. Read prompts/classes.md
4. Read prompts/checklist.md
5. Glob **/*
6. Read web/index.html
7. Write out/response.json
8. Bash python3 -c "import json; d = json.load(open('out/response.json', encoding='utf-8')); assert list(d['responses']) == ['CL-1001', 'CL-1002', 'CL-1003', 'CL-9999']; print('JSON valid')"
