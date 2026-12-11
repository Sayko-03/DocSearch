import streamlit as st
from moteur import Engine, load, tokens

st.set_page_config(page_title="DocSearch", page_icon="🔎", layout="wide")
engine = Engine(load())
st.title("DocSearch")
st.caption("Moteur de recherche documentaire | Intelligence artificielle et technologie")
with st.sidebar:
    st.header("Paramètres")
    mode = st.radio("Modèle de recherche", ["TF-IDF", "Boolean AND", "Boolean OR"])
    st.metric("Documents indexés", len(engine.docs))
    st.metric("Termes uniques", len(engine.index))
search, corpus, index = st.tabs(["Recherche", "Corpus", "Index inversé"])
with search:
    query = st.text_input("Votre requête", placeholder="Exemple : intelligence artificielle")
    if query.strip():
        results = engine.search(query, mode)
        st.caption(f"{len(results)} résultat(s) — termes : {', '.join(tokens(query))}")
        if not results:
            st.info("Aucun document correspondant.")
        for k,score in results:
            with st.container(border=True):
                st.subheader(k.replace("_"," "))
                if score is not None:
                    st.write(f"Similarité cosinus : {score:.4f}")
                    st.progress(min(1.0,score))
                st.write(engine.docs[k][:240] + ("..." if len(engine.docs[k])>240 else ""))
                with st.expander("Lire le document"):
                    st.write(engine.docs[k])
    else:
        st.info("Saisissez un ou plusieurs mots-clés pour commencer.")
with corpus:
    for k,v in engine.docs.items():
        with st.expander(k.replace("_"," ")):
            st.write(v)
with index:
    term = st.text_input("Filtrer les termes de l'index")
    st.dataframe([{"Terme":w,"Documents":", ".join(sorted(ids)),"Fréquence documentaire":len(ids)} for w,ids in sorted(engine.index.items()) if term.lower() in w], use_container_width=True)
