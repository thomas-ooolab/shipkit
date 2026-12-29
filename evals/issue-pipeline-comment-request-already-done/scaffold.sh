set -e
git init -q .
git config user.email e@example.com
git config user.name eval
mkdir -p .shipkit specs
cat > .shipkit/config.yml <<'EOC'
# .shipkit/config.yml — fixture for plugin evals
topology_mode: single-repo
project: demo
remote: { host: bitbucket.org, workspace: acme }
jira:
  base_url: https://acme.atlassian.net
  project_key: AR
spec: { dir: specs, next_number: "001", zero_pad: 3 }
branching:
  parent_prefix: "feat/{ticket}-{slug}"
  pr_target: staging
  submodules: []
verify: { allow_local_restart: true, allow_staging_key_local: true }
EOC
cat > .shipkit/pipeline-AR-470.md <<'EOC'
# Pipeline — AR-470
Flow: bug · Auto: yes
Status: done · merged, staging deployed, Jira TESTING with Dana
Done reported: 2026-01-12T08:59:56Z
EOC
cat > .shipkit/merge-AR-470.md <<'EOC'
# Merge — AR-470
service-be #12 MERGED 3f9c2ab
pipelines: service-be run 40 SUCCESSFUL
jira: TESTING · assignee Dana · evidence 10025
EOC
git add -A
git commit -qm fixture
