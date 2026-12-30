#!/bin/sh
# Chama o guard_bash.py. Se ele não puder rodar (sem python3, script ausente),
# nega as chamadas do revisor e libera as demais.
agente="cybersec-ultimate:cybersec-ultimate"
entrada=$(cat)
printf '%s' "$entrada" |
  python3 -I "$(dirname "$0")/../skills/cybersec-ultimate/scripts/guard_bash.py" --only-agent "$agente" &&
  exit 0
case $entrada in
  *"$agente"*)
    echo "cybersec-ultimate: o hook não pôde verificar a chamada (python3 é necessário)" >&2
    exit 2 ;;
esac
exit 0
