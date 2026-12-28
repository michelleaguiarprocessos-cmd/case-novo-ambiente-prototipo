# Protótipo: tabela de preços em PDF para planilha

Case prático para a vaga de Analista de IA e Automação de Processos.

O problema: todo mês chegam tabelas de preços de fornecedores em PDF, cada
uma num formato. Hoje uma pessoa confere e digita os preços. Erro nessa
etapa aparece depois, no orçamento ou na venda.

A ideia deste protótipo é simples:

**A IA lê, a regra confere, a pessoa decide só a exceção.**

## O que ele faz

1. Lê o PDF da tabela, inclusive página escaneada, usando IA com visão.
2. Organiza cada preço em código, produto, variação, preço e página.
3. Confere regras fixas, sem IA: preço faltando, item sob consulta, grade
   indisponível, correção no fim do documento, promoção com prazo, item
   saindo de linha e preço fora da faixa das grades.
4. Gera uma planilha pronta para usar, com status e motivo. Só os casos
   difíceis vão para conferência humana.

No PDF fictício do case, o resultado foi:

- **104** linhas de produto, variação e preço
- **96** linhas passaram nas conferências
- **8** linhas foram separadas para uma pessoa decidir, com o motivo

## Como rodar a demonstração

```bash
pip install -r requirements.txt
python main.py --exemplo
```

Isso gera `exemplos/planilha-precos-extraidos.xlsx`.

## Como plugar a API de IA

A leitura por API já tem a entrada pronta. Defina as variáveis de ambiente
a partir do modelo em `.env.example`:

```bash
export AI_API_KEY="sua-chave"
export AI_MODEL="modelo-com-visao"
python main.py --pdf caminho/da/tabela.pdf
```

A chave nunca fica no código nem no repositório. O endpoint padrão é
compatível com chat completions e pode ser trocado em `AI_API_URL`.

## Estrutura

```text
main.py                  ponto de entrada
src/
  leitor_pdf.py          leitura por IA com visão e fallback do exemplo
  dados_exemplo.py       dados extraídos do PDF fictício do case
  organizador.py         limpeza e padronização dos itens
  regras.py              conferências fixas e fila de exceções
  gerador_planilha.py    geração do Excel final
  modelos.py             modelo de dados compartilhado
exemplos/                planilha gerada na demonstração
testes/                  teste das contagens do case
```

## Limites honestos

- A leitura do PDF de exemplo foi assistida por IA durante a construção do
  case. O modo `--exemplo` usa esses dados já extraídos como fallback para
  demonstrar organização, regras e planilha sem chave de API.
- A entrada para a API de IA com visão está pronta para plugar, mas o fluxo
  definitivo só deve ser fechado depois de conversar com quem vive o
  processo: quais fornecedores mandam tabela, em que formatos, quem aprova
  exceção e onde o preço precisa morar depois da planilha.
- O protótipo não decide preço sob consulta, grade indisponível nem valor
  suspeito. Isso é decisão humana registrada, não chute da IA.
- Não há integração com sistema da empresa neste protótipo. O destino final
  do preço é uma pergunta do discovery, não uma promessa.

## Próximo passo sugerido

Piloto pequeno com dois ou três fornecedores reais, medindo tempo e erro
antes e depois. Só ampliar se o piloto reduzir tempo e erro, sem exceção
sem dono.
