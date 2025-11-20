# twitter_sentiment_v2.py
# -------------------------------------------
# Análisis de sentimientos en Twitter usando API v2
# con Bearer Token (sin autenticación OAuth 1.0a)
# -------------------------------------------

import re
import requests
import pandas as pd
import matplotlib.pyplot as plt
from textblob import TextBlob

# ===========================
# 1) Configuración del Bearer Token
# ===========================
BEARER_TOKEN = "AAAAAAAAAAAAAAAAAAAAADko5gEAAAAAxI2%2Fwz0Fm0PjKPAXszWUjriTWFA%3D71TgWBTxGk4B4UCcqRCO9Jwo6wKt3MSi5ZpuTHid31PHNKh2nR"

# ===========================
# 2) Limpieza de texto
# ===========================
def limpiar_texto(texto):
    texto = re.sub(r"http\S+", "", texto)
    texto = re.sub(r"www\.\S+", "", texto)
    texto = re.sub(r"@\w+", "", texto)
    texto = re.sub(r"#", "", texto)
    texto = re.sub(r"[^A-Za-zÁÉÍÓÚáéíóúñÑ 0-9]", " ", texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto

# ===========================
# 3) Clasificación de sentimiento
# ===========================
def obtener_sentimiento(texto):
    analisis = TextBlob(texto)
    polaridad = analisis.sentiment.polarity
    if polaridad > 0.1:
        return "positivo"
    elif polaridad < -0.1:
        return "negativo"
    else:
        return "neutral"

# ===========================
# 4) Obtener tweets con API v2
# ===========================
def obtener_tweets_v2(tema, max_tweets=100):
    print(f"🔎 Buscando tweets sobre: {tema}")
    headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}
    url = "https://api.twitter.com/2/tweets/search/recent"

    params = {
        "query": f"{tema} lang:es -is:retweet",
        "max_results": min(max_tweets, 100),
        "tweet.fields": "created_at,public_metrics,text",
        "expansions": "author_id",
        "user.fields": "username"
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code != 200:
        print("Error al hacer la solicitud:", response.status_code, response.text)
        return []

    json_data = response.json()
    tweets = json_data.get("data", [])

    datos = []
    for tweet in tweets:
        texto_original = tweet["text"]
        texto_limpio = limpiar_texto(texto_original)
        sentimiento = obtener_sentimiento(texto_limpio)

        datos.append({
            "fecha": tweet["created_at"],
            "usuario": tweet.get("author_id", ""),
            "texto": texto_original,
            "texto_limpio": texto_limpio,
            "likes": tweet["public_metrics"].get("like_count", 0),
            "retweets": tweet["public_metrics"].get("retweet_count", 0),
            "sentimiento": sentimiento
        })

    print(f"✅ Se obtuvieron {len(datos)} tweets")
    return datos

# ===========================
# 5) Graficar resultados
# ===========================
def graficar_sentimientos(df, tema):
    conteo = df["sentimiento"].value_counts()
    orden = ["negativo", "neutral", "positivo"]
    conteo = conteo.reindex(orden, fill_value=0)

    plt.figure(figsize=(6, 4))
    conteo.plot(kind="bar")
    plt.title(f"Análisis de sentimientos sobre '{tema}'")
    plt.xlabel("Sentimiento")
    plt.ylabel("Número de tweets")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.show()

# ===========================
# 6) Programa principal
# ===========================
def main():
    print("=== Análisis de sentimientos en Twitter (API v2 + Bearer Token) ===\n")

    tema = input("Escribe el trending topic o palabra clave (ej. #Netflix): ")
    if not tema.strip():
        print("Debes escribir un tema. Saliendo...")
        return

    datos = obtener_tweets_v2(tema, max_tweets=100)

    if not datos:
        print("No se encontraron tweets para ese tema.")
        return

    df = pd.DataFrame(datos)
    nombre_archivo = f"tweets_{tema.strip('#').replace(' ', '_')}_v2.json"
    df.to_json(nombre_archivo, orient="records", force_ascii=False)
    print(f"📁 Datos guardados en el archivo: {nombre_archivo}")

    print("\nPrimeros 5 registros:\n")
    print(df[["fecha", "usuario", "texto_limpio", "sentimiento"]].head())

    graficar_sentimientos(df, tema)

if __name__ == "__main__":
    main()
