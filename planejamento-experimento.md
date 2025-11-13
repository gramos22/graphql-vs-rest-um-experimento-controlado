# 🧪 **Planejamento do Experimento – LAB05: GraphQL vs REST**
> Gabriel Ramos & João Pedro Silva
## **1. Objetivo Geral**

Avaliar quantitativamente os benefícios da adoção de APIs GraphQL em comparação com APIs REST, analisando principalmente **tempo de resposta** e **tamanho da resposta** para consultas equivalentes.

---

## **2. Questões de Pesquisa**

* **RQ1:** Respostas às consultas GraphQL são mais rápidas que respostas às consultas REST?
* **RQ2:** Respostas às consultas GraphQL têm tamanho menor que respostas às consultas REST?

---

## **3. Hipóteses**

### **3.1 Hipóteses Nulas (H₀)**

* **H₀₁:** Não há diferença significativa no tempo de resposta entre GraphQL e REST.
* **H₀₂:** Não há diferença significativa no tamanho das respostas entre GraphQL e REST.

### **3.2 Hipóteses Alternativas (H₁)**

* **H₁₁:** Consultas GraphQL têm tempo de resposta menor que consultas REST.
* **H₁₂:** Consultas GraphQL retornam respostas menores (em bytes) que REST.

---

## **4. Variáveis**

### **4.1 Variáveis Dependentes**

* **VD1 — Tempo de resposta (ms):** Tempo entre o envio e o recebimento da resposta.
* **VD2 — Tamanho da resposta (bytes):** Número de bytes do payload retornado.

### **4.2 Variáveis Independentes**

* **VI1 — Tipo de API:** REST vs GraphQL.
* **VI2 — Tipo de consulta:**

  * Dados do usuário
  * Repositórios
  * Issues
  * Pull requests

---

## **5. Tratamentos**

Representam as combinações entre tipo de API e tipo de consulta.

| Tratamento | API     | Tipo de Consulta  |
| ---------- | ------- | ----------------  |
| T1         | REST    | Consulta Simples  |
| T2         | GraphQL | Consulta Simples  |
| T3         | REST    | Consulta Média    |
| T4         | GraphQL | Consulta Média    |
| T5         | REST    | Consulta Complexa |
| T6         | GraphQL | Consulta Complexa |

---

## **6. Objetos Experimentais**

As APIs utilizadas serão:

* **GitHub REST API v3**
* **GitHub GraphQL API v1**

Consultas equivalentes serão definidas, visto que uma consulta GraphQL pode equivaler a múltiplas consultas REST.

---

## **7. Tipo de Projeto Experimental**

Experimento **controlado intra-sujeito**, onde ambos os tratamentos (REST e GraphQL) são aplicados sobre os mesmos objetos experimentais, em condições comparáveis.

---

## **8. Quantidade de Medições**

Para garantir consistência estatística:

* **30 execuções por tratamento**
* Para *3* consultas, teremos:
  `Medições totais = 3 × 2 APIs × 3 repetições = 18  medições`

Cada execução deve registrar:

* Tempo de resposta
* Tamanho da resposta
* Código HTTP
* Timestamp

---

## **9. Ameaças à Validade**

### **9.1 Validade Interna**

* Variações de rede
* Rate limiting da API

### **9.2 Validade Externa**

* Apenas GitHub como fonte de API
* Tipos de consultas limitados

### **9.3 Validade de Construto**

* Medição incorreta do tempo ou tamanho da resposta
* Diferença inerente no formato REST vs GraphQL

### **9.4 Validade de Conclusão**

* Amostragem insuficiente
* Outliers extremos

---

## **10. Preparação do Experimento**

### **10.1 Tecnologias**

* Python 3.12
* Requests
* Pandas
* CSV
* dotenv
* Colab (para execução do script em cloud)

### **10.2 Procedimento de Medição**

Para cada medição:

1. Iniciar cronômetro
2. Enviar requisição
3. Capturar a resposta
4. Armazenar:

   * tempo_total_ms
   * tamanho_bytes
   * status_code
   * timestamp
5. Repetir 3 vezes por consulta em períodos diferentes do dia