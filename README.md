# Previsão de demanda

Projeto em Python para praticar previsão. A ideia veio do meu trabalho com planejamento: saber quantos casos vão entrar nos próximos dias ajuda a montar a escala da equipe.

Os dados são fictícios, criados pelo `gerar\_dados.py`.
![Projeção do mês](imagens/projecao_mes.png)

## O que eu fiz

Testei quatro formas de prever a próxima semana:

1. repetir a semana passada
2. média dos últimos 10 dias úteis
3. média de cada dia da semana (últimas 6 semanas)
4. regressão linear

Para saber qual era a melhor, o código volta no tempo e prevê cada semana só com os dados que existiam antes dela (walk-forward). Usei 16 semanas para escolher o método e outras 8 para testar.

## Resultado

![Erro de cada método](imagens/erro_por_metodo.png)

|Produto|Melhor método|Erro no teste|
|-|-|-|
|A|Regressão|10,0%|
|B|Média por dia da semana|13,7%|
|C|Regressão|17,4%|

O erro é a soma das diferenças entre real e previsto, dividida pelo total real .

A regressão não ganhou em todos. O produto B mudou de volume no meio do ano, e nele a média por dia da semana foi melhor.

## Como rodar

```bash
pip install -r requirements.txt
python gerar\_dados.py
python previsao.py
python graficos.py
```

Para rodar os testes: `pytest`

## Próximos passos

* \[ ] Buscar os feriados automaticamente (hoje estão fixos no código)
* \[ ] Melhorar a faixa do fechamento, que ainda está estreita
* \[ ] Testar outros métodos

Usei IA como apoio no desenvolvimento.

