# usage: mkcfg.sh <tag>  (run after source env.sh); writes $HERMES_HOME/config.yaml
mkdir -p $HERMES_HOME
cat > $HERMES_HOME/config.yaml <<Y
model:
  provider: custom
  base_url: http://127.0.0.1:18190/t/$1/v1
  default: mock-model
  api_key: MOCK_KEY
  context_length: 200000
security:
  allow_lazy_installs: false
Y
