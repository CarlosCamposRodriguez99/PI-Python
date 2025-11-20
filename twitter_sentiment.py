# twitter_sentiment.py
# -------------------------------------------
# Análisis de sentimientos en Twitter
# usando Tweepy + Pandas + TextBlob + Matplotlib
# -------------------------------------------

import re
import tweepy
import pandas as pd
import matplotlib.pyplot as plt

from textblob import TextBlob
from config_twitter import (
    CONSUMER_KEY,
    CONSUMER_SECRET,
    ACCESS_TOKEN,
    ACCESS_TOKEN_SECRET,
)

# ===========================
# 1) Autenticación con Twitter
# ===========================
def autenticar_twitter():
    """
    Crea el objeto API de Tweepy usando OAuth 1.0a
    con las claves de config_twitter.py
    """
    auth = tweepy.OAuth1UserHandler(
        CONSUMER_KEY,
        CONSUMER_SECRET,
        ACCESS_TOKEN,
        ACCESS_TOKEN_SECRET
    )

    api = tweepy.API(auth, wait_on_rate_limit=True)
    try:
        api.verify_credentials()
        print("✅ Autenticación exitosa con la API de Twitter")
    except Exception as e:
        print("❌ Error al autenticar:", e)
        raise e
    return api


# ===========================
# 2) Limpieza de texto
# ===========================
def limpiar_texto(texto):
    """
    Limpia el texto del tweet:
    - quita URLs
    - quita menciones (@usuario)
    - quita hashtags (#tema) pero deja la palabra
    - quita caracteres especiales sobrantes
    """
    texto = re.sub(r"http\S+", "", texto)           # URLs
    texto = re.sub(r"www.\S+", "", texto)           # URLs
    texto = re.sub(r"@\w+", "", texto)              # menciones
    texto = re.sub(r"#", "", texto)                 # solo el símbolo #
    texto = re.sub(r"[^A-Za-zÁÉÍÓÚáéíóúñÑ0-9 ]", " ", texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto


# ===========================
# 3) Clasificación de sentimiento
# ===========================
def obtener_sentimiento(texto):
    """
    Calcula la polaridad con TextBlob (-1 a 1) y
    devuelve una etiqueta: positivo / negativo / neutral
    """
    analisis = TextBlob(texto)

    # TextBlob está optimizado para inglés; para un trabajo
    # escolar es suficiente como ejemplo de análisis de sentimientos.
    polaridad = analisis.sentiment.polarity

    if polaridad > 0.1:
        return "positivo"
    elif polaridad < -0.1:
        return "negativo"
    else:
        return "neutral"


# ===========================
# 4) Obtener tweets de un tema
# ===========================
def obtener_tweets(api, tema, max_tweets=200):
    """
    Descarga tweets recientes sobre 'tema' en español.
    Devuelve una lista de diccionarios lista para Pandas.
    """
    print(f"🔎 Buscando tweets sobre: {tema}")

    datos = []

    # Usamos Cursor para paginar resultados (API v1.1)
    # q = tema, idioma español, excluimos retweets ("-filter:retweets")
    consulta = f"{tema} -filter:retweets"

    for tweet in tweepy.Cursor(
        api.search_tweets,
        q=consulta,
        lang="es",
        tweet_mode="extended"
    ).items(max_tweets):

        texto_original = tweet.full_text
        texto_limpio = limpiar_texto(texto_original)
        sentimiento = obtener_sentimiento(texto_limpio)

        datos.append({
            "fecha": tweet.created_at,
            "usuario": tweet.user.screen_name,
            "texto": texto_original,
            "texto_limpio": texto_limpio,
            "likes": tweet.favorite_count,
            "retweets": tweet.retweet_count,
            "sentimiento": sentimiento
        })

    print(f"✅ Se obtuvieron {len(datos)} tweets")
    return datos


# ===========================
# 5) Graficar resultados
# ===========================
def graficar_sentimientos(df, tema):
    """
    Genera una gráfica de barras con el conteo
    de tweets positivos/negativos/neutrales.
    """
    conteo = df["sentimiento"].value_counts()

    # Orden sugerido: negativo, neutral, positivo
    orden = ["negativo", "neutral", "positivo"]
    conteo = conteo.reindex(orden, fill_value=0)

    plt.figure(figsize=(6, 4))
    conteo.plot(kind="bar")

    plt.title(f"Análisis de sentimientos sobre '{tema}'")
    plt.xlabel("Sentimiento")
    plt.ylabel("Número de tweets")
    plt.xticks(rotation=0)
    plt.tight_layout()

    # muestra la gráfica en pantalla
    plt.show()


# ===========================
# 6) Función principal
# ===========================
def main():
    print("=== Análisis de sentimientos en Twitter (Tweepy + TextBlob) ===\n")

    api = autenticar_twitter()

    tema = input("Escribe el trending topic o palabra clave (ej. #Netflix): ")
    if not tema.strip():
        print("Debes escribir un tema. Saliendo...")
        return

    # 1) Obtener tweets
    datos = obtener_tweets(api, tema, max_tweets=200)

    if not datos:
        print("No se encontraron tweets para ese tema.")
        return

    # 2) Convertir a DataFrame de Pandas
    df = pd.DataFrame(datos)

    # 3) Guardar a JSON (ejemplo de almacenamiento de datos)
    nombre_archivo = f"tweets_{tema.strip('#').replace(' ', '_')}.json"
    df.to_json(nombre_archivo, orient="records", force_ascii=False)
    print(f"📁 Datos guardados en el archivo: {nombre_archivo}")

    # 4) Ver algunos resultados en consola
    print("\nPrimeros 5 registros:\n")
    print(df[["fecha", "usuario", "texto_limpio", "sentimiento"]].head())

    # 5) Graficar distribución de sentimientos
    graficar_sentimientos(df, tema)


if __name__ == "__main__":
    main()
