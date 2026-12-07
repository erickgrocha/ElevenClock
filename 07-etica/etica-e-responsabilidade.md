# 07 — Ética e Responsabilidade do Engenheiro de Software

Com base na investigação do código-fonte, histórico do Git e comportamento de rede do ElevenClock, foram identificadas e analisadas as seguintes questões éticas (conforme Slide 25):

---

## 1. Licenciamento e Reuso de Código

- **Problema identificado:**
  - O arquivo [LICENSE](../LICENSE) na raiz do repositório define a licença **GNU General Public License v3.0 (GPL-3.0)** desde o commit `4b8de83` (16/01/2022), após mudanças anteriores entre Apache-2.0 (`f030521`) e MIT (`b022806`).
  - Entretanto, o [README original](../01-discovery/README-ElevenClock-original.md#L8) do ElevenClock afirma que o software está sob **Apache License 2.0**, gerando informações contraditórias sobre os termos de uso, modificação e redistribuição do código.
  - Além disso, o diretório [`elevenclock/external/`](../elevenclock/external) reutiliza código adaptado de terceiros com avisos próprios (como `"All rights reserved"` em [`WnfReader.py`](../elevenclock/external/WnfReader.py#L9) e trechos do `tzlocal` sob licença MIT em [`timezones.py`](../elevenclock/external/timezones.py)).
- **Responsabilidade do engenheiro de software:**
  - Manter os metadados e documentos de licenciamento consistentes entre `LICENSE`, `README.md` e código-fonte.
  - Respeitar as obrigações de copyleft da GPL-3.0 (manter o código derivado aberto sob a mesma licença e preservar avisos de autoria/alterações) e verificar a compatibilidade de qualquer código reutilizado.

---

## 2. Privacidade e Uso de Dados

- **Problema identificado:**
  - Quando a sincronização com a internet está habilitada, o aplicativo realiza requisições HTTP sem criptografia para `http://worldtimeapi.org/api/ip` ([`elevenclock/__init__.py`](../elevenclock/__init__.py#L1478)), expondo o endereço IP do usuário a um serviço terceiro.
  - O aplicativo também consulta periodicamente `marticliment.com` para verificar atualizações ([`elevenclock/__init__.py`](../elevenclock/__init__.py#L100-L103)) e anúncios ([`elevenclock/settings.py`](../elevenclock/settings.py#L3312)), além de abrir uma URL externa com informações do sistema e traceback na *query string* caso ocorra falha crítica ([`elevenclock/__init__.py`](../elevenclock/__init__.py#L2016-L2035)).
  - Como o repositório original foi arquivado em 10/09/2025, domínios externos consultados automaticamente podem se tornar um risco caso mudem de controle no futuro.
- **Responsabilidade do engenheiro de software:**
  - Proteger os dados dos usuários utilizando conexões seguras (HTTPS) e validando integridade de recursos baixados.
  - Minimizar a coleta/exposição de dados (como IP e informações de ambiente), informar com transparência quais dados são enviados para fora da máquina local e oferecer controles claros para desativar acessos à rede.

---

## Observação Adicional — Sustentabilidade (Consumo de Recursos)
- Cada instância de `Clock` executa laços contínuos com `time.sleep` de `0,1 s` a `0,25 s` ([`elevenclock/__init__.py`](../elevenclock/__init__.py#L1202) e [`L1338`](../elevenclock/__init__.py#L1338)), multiplicados pelo número de monitores e relógios auxiliares. No modo de baixo consumo (`EnableLowCpuMode`), o intervalo de `updateTextLoop()` na linha 1338 fica invertido (`0.1 if LOW_CPU_MODE else 0.25`), aumentando a frequência de atualização em vez de reduzi-la — um ponto de atenção ligado à eficiência energética e consumo de bateria em notebooks.
