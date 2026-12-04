# AGRONEXO Sentinela (instrumento de pesagem)

Este instrumento é planejado como **instrumento científico**, e não como um ESP32 lendo sensores. Ele só existe se responder às perguntas abaixo.

## O que o instrumento é

- **Hipótese que testa:** o peso e o estado dos lotes na chegada diferem, de forma mensurável, do que foi declarado na expedição.
- **Variável que mede:** massa do lote, temperatura e umidade do ambiente, sempre com data e hora.
- **Incerteza que reduz:** a diferença entre a quantidade informada e a quantidade recebida.
- **Viés que elimina:** o viés de declaração e de arredondamento, porque a pesagem é automática.
- **Dado novo que produz:** uma série de pesos por lote, com data e hora, que hoje não existe.

## Hardware mínimo

ESP32, conversor HX711 com célula de carga, sensor de temperatura e umidade SHT31, cartão SD e fonte. Na primeira versão não há câmera, visão computacional nem GPS. O custo ainda não foi cotado.

## Duas etapas

1. **Bancada** (não depende de ninguém): montar o aparelho, calibrar a balança com pesos conhecidos, registrar a incerteza da medição e fazer um experimento de perda de massa com hortaliças compradas em feira, pesadas em intervalos regulares, com temperatura e umidade.
2. **Campo** (somente se um parceiro aceitar): instalar num ponto de recebimento e comparar o peso informado com o peso recebido.

## Ainda não existe

Nenhum código de firmware nesta pasta. O protocolo de calibração será escrito junto com a montagem.
