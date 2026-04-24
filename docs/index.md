# Documentação: Assistente de Lances WEB

## 1. Visão Geral
Este projeto é um assistente automatizado desenvolvido em Python utilizando a biblioteca Selenium WebDriver. O objetivo do sistema é monitorar alterações no valor de um elemento específico em uma página da web (identificado via XPath) e, ao detectar uma mudança, registrar automaticamente os valores (antigo e novo) em um formulário público do Google Forms.

---

## 2. Lógica de Funcionamento

A arquitetura do código foi construída para ser resiliente e interativa, seguindo as seguintes etapas lógicas:

1. **Entrada e Validação Segura:** O sistema inicia solicitando inputs do usuário (Nome, URL do produto, XPath do preço e URL do Google Forms). Utilizamos Expressões Regulares (Regex) e a biblioteca `urllib` para garantir que os dados inseridos são válidos antes de iniciar o navegador, prevenindo travamentos precoces.
2. **Inicialização do WebDriver:** O Selenium é instanciado em modo otimizado (desabilitando GPU) e com regras de *timeout* (tempo limite) globais de 30 segundos. Isso garante que, se a página alvo for pesada ou a internet cair, o sistema não trave infinitamente.
3. **Loop de Monitoramento (Polling):** O núcleo do sistema é um laço `while True`. A cada 10 segundos, o bot utiliza o conceito de *Explicit Wait* (`WebDriverWait`) para aguardar até 15 segundos pela presença do elemento na tela. 
4. **Condicional de Estado:** O sistema armazena o valor lido na variável `valor_atual`. Em cada iteração, ele compara o texto recém-extraído da página com essa variável.
5. **Gatilho de Ação (Callback):** Se `texto_coletado != valor_atual`, o sistema aciona a função `interagir_outra_pagina()`. Esta função abre uma nova aba no navegador, navega até o Google Forms, localiza os campos de input, injeta os dados e clica no botão de enviar, retornando à aba original logo em seguida para não interromper o monitoramento.
6. **Controle de Exceções e Logs:** Todo o processo é envelopado em blocos `try...except`, capturando erros de *Timeout* e elementos não encontrados, além de registrar cada passo em um arquivo `registro_acoes.log`.

---

## 3. Análise de Complexidade (Big O)

A avaliação do algoritmo principal do nosso script foca no loop de monitoramento, que é a operação contínua do sistema.

* **Validações Iniciais:** O uso de Regex para validar nomes de tamanho $N$ possui complexidade de tempo O(N). A validação de URLs possui complexidade de tempo em função do tamanho da string da URL. Por serem strings curtas, na prática, comportam-se como O(1).
* **Loop Principal (Monitoramento):** A cada iteração (ciclo de espera de 10 segundos), o algoritmo executa uma busca de elemento e uma comparação de strings simples. 
* **Tempo Constante:** Desconsiderando o tempo de latência da rede e a complexidade interna de renderização do motor do navegador (DOM), a lógica escrita no código do nosso lado verifica *um* caminho de XPath, lê *um* texto e faz *uma* comparação por ciclo.

Portanto, a complexidade de tempo do nosso algoritmo a cada ciclo de execução é de **O(1) (Tempo Constante)**. O consumo de processamento da nossa aplicação não cresce independentemente do valor do produto ou do tempo em que ele fica rodando, tornando-o extremamente leve e eficiente para execução prolongada.