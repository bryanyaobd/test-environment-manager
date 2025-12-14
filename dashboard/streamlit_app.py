import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Test Environment Manager", page_icon="🖥️", layout="wide")

API_URL = "http://localhost:5000/api"

def fetch_data(endpoint):
    try:
        response = requests.get(f"{API_URL}/{endpoint}")
        return response.json() if response.status_code == 200 else None
    except:
        st.error("❌ Erreur de connexion à l'API")
        return None

st.title("🖥️ Test Environment Manager Dashboard")
st.markdown("---")

with st.sidebar:
    st.header("Navigation")
    page = st.selectbox("Page", ["Vue d'ensemble", "Demandes", "Environnements", "KPI"])
    if st.button("🔄 Rafraîchir"):
        st.rerun()

# ==================== VUE D'ENSEMBLE ====================
if page == "Vue d'ensemble":
    st.header("📊 Vue d'ensemble")
    kpi_data = fetch_data("kpi/summary")
    
    if kpi_data:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Demandes", kpi_data['requests']['total'], 
                     delta=f"{kpi_data['requests']['pending']} en attente")
        with col2:
            st.metric("Résolues", kpi_data['requests']['resolved'],
                     delta=f"{round((kpi_data['requests']['resolved']/kpi_data['requests']['total']*100) if kpi_data['requests']['total'] > 0 else 0, 1)}%")
        with col3:
            st.metric("Environnements Actifs", 
                     f"{kpi_data['environments']['active']}/{kpi_data['environments']['total']}")
        with col4:
            st.metric("Temps Moy. Résolution", f"{kpi_data['avg_resolution_time_hours']}h")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Statut des demandes")
        requests_data = fetch_data("requests")
        if requests_data and len(requests_data) > 0:
            df_requests = pd.DataFrame(requests_data)
            status_counts = df_requests['status'].value_counts()
            fig = px.pie(values=status_counts.values, names=status_counts.index,
                        title="Répartition par statut")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Aucune demande à afficher")
    
    with col2:
        st.subheader("Disponibilité des environnements")
        envs_data = fetch_data("environments")
        if envs_data and len(envs_data) > 0:
            df_envs = pd.DataFrame(envs_data)
            fig = go.Figure(data=[
                go.Bar(x=df_envs['name'], y=df_envs['availability'],
                      marker_color=['green' if x >= 95 else 'orange' if x >= 80 else 'red' 
                                   for x in df_envs['availability']])
            ])
            fig.update_layout(title="Disponibilité (%)", yaxis_range=[0, 100])
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Aucun environnement à afficher")

# ==================== DEMANDES ====================
elif page == "Demandes":
    st.header("📝 Gestion des Demandes")
    
    with st.expander("➕ Créer une nouvelle demande", expanded=False):
        with st.form("create_new_request"):
            col1, col2 = st.columns(2)
            with col1:
                title = st.text_input("Titre*")
                request_type = st.selectbox("Type*", ["refresh", "habilitation", "deployment", "fix"])
                priority = st.selectbox("Priorité*", ["low", "medium", "high", "critical"])
            with col2:
                requester = st.text_input("Demandeur (email)*")
                environment_id = st.number_input("ID Environnement", min_value=1, value=1)
            
            description = st.text_area("Description")
            submitted = st.form_submit_button("✅ Créer la demande")
            
            if submitted and title and requester:
                try:
                    response = requests.post(f"{API_URL}/requests", json={
                        'title': title, 'description': description,
                        'request_type': request_type, 'priority': priority,
                        'requester': requester, 'environment_id': environment_id
                    })
                    if response.status_code == 201:
                        st.success("✅ Demande créée !")
                        st.balloons()
                        st.rerun()
                except:
                    st.error("❌ Erreur de connexion")
    
    st.markdown("---")
    st.subheader("📋 Liste des demandes")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        filter_status = st.selectbox("Filtrer par statut", ["Tous", "pending", "in_progress", "resolved", "closed"])
    with col2:
        filter_priority = st.selectbox("Filtrer par priorité", ["Tous", "low", "medium", "high", "critical"])
    with col3:
        filter_type = st.selectbox("Filtrer par type", ["Tous", "refresh", "habilitation", "deployment", "fix"])
    
    requests_data = fetch_data("requests")
    if requests_data and len(requests_data) > 0:
        df = pd.DataFrame(requests_data)
        
        if filter_status != "Tous":
            df = df[df['status'] == filter_status]
        if filter_priority != "Tous":
            df = df[df['priority'] == filter_priority]
        if filter_type != "Tous":
            df = df[df['request_type'] == filter_type]
        
        if len(df) > 0:
            for idx, req in df.iterrows():
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                
                with col1:
                    emoji = "⏳" if req['status'] == 'pending' else "🔄" if req['status'] == 'in_progress' else "✅"
                    st.markdown(f"**{emoji} {req['title']}**")
                    st.caption(f"ID: {req['id']} | Type: {req['request_type']} | Demandeur: {req['requester']}")
                
                with col2:
                    color = "red" if req['priority'] == 'critical' else "orange" if req['priority'] == 'high' else "blue"
                    st.markdown(f":{color}[{req['priority']}]")
                
                with col3:
                    st.markdown(f"**{req['status']}**")
                
                with col4:
                    if req['status'] == 'pending':
                        if st.button("▶️ Démarrer", key=f"btn_{req['id']}"):
                            requests.put(f"{API_URL}/requests/{req['id']}", json={'status': 'in_progress'})
                            st.rerun()
                    elif req['status'] == 'in_progress':
                        if st.button("✅ Résoudre", key=f"btn_{req['id']}"):
                            requests.put(f"{API_URL}/requests/{req['id']}", json={'status': 'resolved'})
                            st.rerun()
                
                st.markdown("---")
        else:
            st.info("Aucune demande ne correspond aux filtres")
    else:
        st.info("Aucune demande à afficher")

# ==================== ENVIRONNEMENTS ====================
elif page == "Environnements":
    st.header("🖥️ Environnements de Tests")
    
    with st.expander("➕ Créer un nouvel environnement", expanded=False):
        with st.form("new_environment_form"):
            col1, col2 = st.columns(2)
            with col1:
                env_name = st.text_input("Nom de l'environnement*", placeholder="Ex: PROD-02")
                env_type = st.selectbox("Type*", ["dev", "test", "uat", "preprod", "production"])
                env_url = st.text_input("URL*", placeholder="Ex: https://prod02.company.com")
            with col2:
                env_status = st.selectbox("Statut initial", ["active", "maintenance", "inactive"])
                availability = st.number_input("Disponibilité initiale (%)", min_value=0.0, max_value=100.0, value=100.0)
            
            submitted_env = st.form_submit_button("✅ Créer l'environnement")
            
            if submitted_env:
                if env_name and env_url:
                    try:
                        response = requests.post(f"{API_URL}/environments", json={
                            'name': env_name, 'env_type': env_type, 'url': env_url,
                            'status': env_status, 'availability': availability
                        })
                        if response.status_code == 201:
                            st.success(f"✅ Environnement '{env_name}' créé avec succès !")
                            st.balloons()
                            st.rerun()
                        else:
                            st.error(f"❌ Erreur : {response.status_code}")
                    except Exception as e:
                        st.error(f"❌ Erreur de connexion : {str(e)}")
                else:
                    st.warning("⚠️ Veuillez remplir tous les champs obligatoires (*)")
    
    st.markdown("---")
    st.subheader("📋 Liste des environnements")
    
    col1, col2 = st.columns(2)
    with col1:
        filter_type = st.selectbox("Filtrer par type", ["Tous", "dev", "test", "uat", "preprod", "production"])
    with col2:
        filter_status = st.selectbox("Filtrer par statut", ["Tous", "active", "maintenance", "inactive", "down"])
    
    envs_data = fetch_data("environments")
    
    if envs_data and len(envs_data) > 0:
        df_envs = pd.DataFrame(envs_data)
        
        if filter_type != "Tous":
            df_envs = df_envs[df_envs['env_type'] == filter_type]
        if filter_status != "Tous":
            df_envs = df_envs[df_envs['status'] == filter_status]
        
        if len(df_envs) > 0:
            for _, env in df_envs.iterrows():
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                
                with col1:
                    status_icon = "🟢" if env['status'] == 'active' else "🔴" if env['status'] == 'down' else "🟡"
                    st.markdown(f"### {status_icon} {env['name']} ({env['env_type']})")
                    if env['url']:
                        st.caption(f"🔗 {env['url']}")
                
                with col2:
                    avail_color = "green" if env['availability'] >= 95 else "orange" if env['availability'] >= 80 else "red"
                    st.markdown(f"**Disponibilité**")
                    st.markdown(f":{avail_color}[{env['availability']:.1f}%]")
                
                with col3:
                    st.markdown(f"**Statut**")
                    st.markdown(f"{env['status']}")
                
                with col4:
                    if st.button("🔄 Refresh", key=f"refresh_{env['id']}"):
                        try:
                            response = requests.post(f"{API_URL}/environments/{env['id']}/refresh")
                            if response.status_code == 200:
                                st.success(f"✅ Refresh lancé pour {env['name']}")
                                st.rerun()
                        except:
                            st.error("❌ Erreur")
                
                st.markdown("---")
        else:
            st.info("Aucun environnement ne correspond aux filtres")
    else:
        st.info("Aucun environnement à afficher. Créez-en un ci-dessus !")

# ==================== KPI ====================
elif page == "KPI":
    st.header("📈 KPI & Rapports")
    
    kpi_data = fetch_data("kpi/summary")
    
    if kpi_data:
        st.subheader("📊 Indicateurs Clés")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info(f"""
            **📝 Demandes**
            - Total: {kpi_data['requests']['total']}
            - Résolues: {kpi_data['requests']['resolved']}
            - En attente: {kpi_data['requests']['pending']}
            """)
        
        with col2:
            st.info(f"""
            **🖥️ Environnements**
            - Total: {kpi_data['environments']['total']}
            - Actifs: {kpi_data['environments']['active']}
            """)
        
        st.markdown("---")
        
        col3, col4 = st.columns(2)
        with col3:
            st.metric("⏱️ Temps moyen de résolution", 
                     f"{kpi_data['avg_resolution_time_hours']:.2f} heures")
        
        with col4:
            if st.button("📥 Générer & Télécharger Rapport Excel"):
                with st.spinner("Génération du rapport en cours..."):
                    try:
                        response = requests.post(f"{API_URL}/kpi/generate-excel")
                        if response.status_code == 200:
                            data = response.json()
                            if data.get('success'):
                                filename = data['filename']
                                download_url = f"{API_URL}/kpi/download-excel/{filename}"
                                
                                st.success(f"✅ Rapport généré avec succès !")
                                
                                st.markdown(f"""
                                <a href="{download_url}" download="{filename}">
                                    <button style="
                                        background-color: #4CAF50;
                                        color: white;
                                        padding: 12px 24px;
                                        border: none;
                                        border-radius: 8px;
                                        cursor: pointer;
                                        font-size: 16px;
                                        font-weight: bold;
                                        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                                    ">
                                        📥 Télécharger le rapport Excel
                                    </button>
                                </a>
                                """, unsafe_allow_html=True)
                                
                                st.caption(f"📄 Fichier: {filename}")
                                st.balloons()
                            else:
                                st.error(f"❌ {data.get('message')}")
                        else:
                            st.error("❌ Erreur lors de la génération")
                    except Exception as e:
                        st.error(f"❌ Erreur: {str(e)}")
    else:
        st.error("❌ Impossible de récupérer les KPI")