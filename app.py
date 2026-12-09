
import streamlit as st # Cria a interface
import requests # Realiza consultas à API
import pandas as pd # Organiza os dados
import plotly.express as px # Cria os gráficos


URL_CLIMA = "https://api.openweathermap.org/data/2.5/weather"
URL_PREVISAO = "https://api.openweathermap.org/data/2.5/forecast"

# Configurações da página
st.set_page_config(page_title="Consulta Meteorológica", layout="centered")

# Chave da API
CHAVE_API = "sua chave"


# Consulta os dados meteorológicos na API
def buscar_dados(url, cidade):
    parametros = {
        "q": cidade,
        "appid": CHAVE_API,
        "units": "metric",
        "lang": "pt_br"
    }

    try:
        resposta = requests.get(url, params=parametros, timeout=15)

        if resposta.status_code == 404:
            st.error("Cidade não encontrada.")
            return None
        elif resposta.status_code == 401:
            st.error("Chave da API inválida ou não ativada.")
            return None
        elif resposta.status_code == 429:
            st.error("Limite de consultas atingido.")
            return None

        resposta.raise_for_status()
        dados = resposta.json()

        if not isinstance(dados, dict):
            st.error("A API retornou uma resposta inválida.")
            return None

        if url == URL_CLIMA:
            if not all(campo in dados for campo in ("main", "weather", "wind", "name")) or not dados["weather"]:
                st.error("Dados do clima atual incompletos.")
                return None
        elif url == URL_PREVISAO:
            if not isinstance(dados.get("list"), list) or not dados["list"]:
                st.error("Previsão meteorológica indisponível.")
                return None

        return dados

    except requests.exceptions.RequestException:
        st.error("Erro de conexão com a API.")
    except ValueError:
        st.error("Não foi possível interpretar a resposta da API.")

    return None


# Apresenta as condições 
def mostrar_clima(dados):
    clima = dados["weather"][0]

    st.subheader(f"Clima em {dados['name']}")

    # Mostra o ícone correspondente ao clima
    st.image(
        f"https://openweathermap.org/img/wn/{clima['icon']}@2x.png",
        width=80
    )

    st.write(f"**{clima['description'].capitalize()}**")

    # Organiza os indicadores em colunas
    col1, col2 = st.columns(2)
    col1.metric("Temperatura", f"{dados['main']['temp']:.1f} °C")
    col2.metric("Sensação térmica", f"{dados['main']['feels_like']:.1f} °C")

    col3, col4 = st.columns(2)
    col3.metric("Umidade", f"{dados['main']['humidity']}%")
    col4.metric("Vento", f"{dados['wind']['speed']} m/s")

    st.metric("Pressão atmosférica", f"{dados['main']['pressure']} hPa")


# Organiza a previsão e apresenta o gráfico
def mostrar_previsao(dados):
    st.subheader("Previsão para os próximos dias")

    previsoes = []

    # Percorre os horários fornecidos pela API
    for item in dados["list"]:
        previsoes.append({
            "Data": item["dt_txt"],
            "Temperatura": item["main"]["temp"]
        })

    # Organiza os dados em uma tabela
    df = pd.DataFrame(previsoes)
    df["Data"] = pd.to_datetime(df["Data"])
    df["Dia"] = df["Data"].dt.date

    # Calcula as temperaturas médias, mínimas e máximas
    dias = df.groupby("Dia")["Temperatura"].agg(["mean", "min", "max"])

    for data, valores in dias.head(5).iterrows():
        st.write(f"**{data.strftime('%d/%m')}**")
        st.write(
            f"Média: {valores['mean']:.1f} °C | "
            f"Mínima: {valores['min']:.1f} °C | "
            f"Máxima: {valores['max']:.1f} °C"
        )

    # Cria o gráfico de variação da temperatura
    grafico = px.line(
        df,
        x="Data",
        y="Temperatura",
        markers=True,
        labels={
            "Data": "Data e horário",
            "Temperatura": "Temperatura (°C)"
        },
        title="Variação prevista de temperatura"
    )

    st.plotly_chart(grafico, use_container_width=True)


# Interface principal do aplicativo
st.title("Consulta de Condições Meteorológicas")
st.write("Consulte as condições climáticas de uma cidade.")

# Campo para pesquisar a cidade
cidade = st.text_input(
    "Digite o nome da cidade",
    placeholder="digite o nome da cidade"
)

# Executa as consultas quando o botão é pressionado
if st.button("Consultar clima"):

    if not cidade.strip():
        st.warning("Digite o nome de uma cidade.")

    else:
        clima = buscar_dados(URL_CLIMA, cidade.strip())

        if clima:
            st.divider()
            mostrar_clima(clima)

            # Consulta a previsão dos próximos dias
            previsao = buscar_dados(URL_PREVISAO, cidade.strip())

            if previsao:
                st.divider()
                mostrar_previsao(previsao)
