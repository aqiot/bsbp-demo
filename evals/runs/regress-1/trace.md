1. Read prompts/response.md
1. Read task.md
1. Read sources/method.md
1. Read demo-data/clients.json
1. Glob memory/**/*
2. Read memory/semantic/statuses.md
2. Read memory/semantic/glossary.md
2. Read memory/episodic/2026-03-restriction-in-log.md
2. Read sources/screen.json
2. Read README.md
3. Glob {skills,examples,runs,prompts,out}/**/*
3. Grep restrictedUntil|ACTIVE|RESTRICTED|CLOSED
3. Read examples/spec.md
3. Read examples/Products.java
3. Read examples/checklist.md
4. Grep statuses\.md|ARREST|CLIENT_REQUEST
4. Bash ls -la out memory/semantic
5. Write out/response.json
