# Plano de implementação

## Objetivo

Transformar o MVP em uma aplicação previsível, testável e segura para demonstrações.
O sistema calcula o risco com regras Python e usa o Gemini somente para redigir alertas.

## Arquitetura proposta

```text
Streamlit
   |
   v
Orquestrador
   |----> Open-Meteo ----> previsão estruturada
   |                         |
   |                         v
   |                   motor de risco
   |                         |
   |                         v
   `----> Gemini <---- contexto sem telefone
               |
               v
          alerta preventivo
```

## Fases

### Fase 1: domínio e decisão

- Criar modelos Pydantic para clientes, previsão, risco e resultado.
- Criar regras determinísticas para cada tipo de seguro.
- Tratar seguros combinados e empresariais.
- Criar testes para limites, eventos e dados inválidos.

### Fase 2: dados meteorológicos

- Retornar dados estruturados da Open-Meteo.
- Analisar uma janela de 48 horas.
- Adicionar timeout, retentativas e erros específicos.
- Preservar códigos de tempestade e granizo.

### Fase 3: comunicação

- Enviar ao Gemini somente os dados necessários.
- Limitar o alerta a 160 caracteres.
- Usar uma mensagem local se a IA não estiver configurada.
- Diferenciar geração, simulação e envio real.

### Fase 4: interface

- Aplicar um visual minimalista e responsivo.
- Mostrar indicadores antes dos detalhes.
- Mascarar telefones.
- Mostrar estados de sucesso, atenção e erro.

### Fase 5: operação

- Adicionar testes e integração contínua.
- Fixar faixas compatíveis das dependências.
- Executar o contêiner com um usuário sem privilégios.
- Atualizar a documentação e os exemplos de configuração.

## Critérios de conclusão

- O motor de risco não depende do LLM.
- Uma falha meteorológica não produz uma decisão de risco.
- Os testes cobrem regras, limites e erros de integração.
- A interface não mostra telefones completos.
- O sistema funciona sem Gemini no modo de demonstração.
- A documentação descreve o fluxo que o código executa.
