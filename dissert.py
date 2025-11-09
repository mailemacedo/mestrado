import requests
import json
import time
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

plt.style.use('default')
sns.set_palette("husl")


TOKEN = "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"  
HEADERS = {
    'Authorization': f'token {TOKEN}',
    'Accept': 'application/vnd.github.v3+json'
}

def testar_token():
    print(" Testando token...")
    try:
        response = requests.get('https://api.github.com/user', headers=HEADERS)
        if response.status_code == 200:
            user_data = response.json()
            print(f" Token VÁLIDO! Usuário: {user_data['login']}")
            return True
        else:
            print(f"Token INVÁLIDO. Erro: {response.status_code}")
            return False
    except Exception as e:
        print(f"Erro ao testar token: {e}")
        return False

def search_mlops_ecosystem():
    """Busca repositórios MLOps do ecossistema"""
    
    mlops_repos = [
        'kubeflow/kubeflow', 'mlflow/mlflow', 'feast-dev/feast',
        'tensorflow/tfx', 'Netflix/metaflow', 'flyteorg/flyte',
        'bentoml/BentoML', 'seldonio/seldon-core'
    ]
    
    results = []
    
    print(" Buscando repositórios MLOps...")
    
    for repo_name in mlops_repos:
        try:
            url = f"https://api.github.com/repos/{repo_name}"
            response = requests.get(url, headers=HEADERS)
            
            if response.status_code == 200:
                item = response.json()
                repo_info = {
                    'category': 'mlops',
                    'repo_name': item['full_name'],
                    'description': item['description'],
                    'url': item['html_url'],
                    'stars': item['stargazers_count'],
                    'forks': item['forks_count'],
                    'updated_at': item['updated_at']
                }
                results.append(repo_info)
                print(f" {item['full_name']} - {item['stargazers_count']} stars")
                
            time.sleep(1)
            
        except Exception as e:
            print(f" Erro em {repo_name}: {e}")
    
    return results

def search_academic_repos():
    """Busca repositórios acadêmicos e de referência"""
    
    academic_terms = [
        'machine learning', 'deep learning', 'scikit-learn', 
        'tensorflow', 'pytorch', 'research', 'academic'
    ]
    
    academic_results = []
    
    for term in academic_terms:
        print(f"Buscando acadêmico: {term}")
        
        search_url = f"https://api.github.com/search/repositories?q={term}+in:name,description&sort=stars&order=desc&per_page=5"
        
        try:
            response = requests.get(search_url, headers=HEADERS)
            response.raise_for_status()
            data = response.json()
            
            for item in data.get('items', [])[:3]:
                if not any(r['repo_name'] == item['full_name'] for r in academic_results):
                    repo_info = {
                        'category': 'academic',
                        'search_term': term,
                        'repo_name': item['full_name'],
                        'description': item['description'],
                        'url': item['html_url'],
                        'stars': item['stargazers_count'],
                        'updated_at': item['updated_at']
                    }
                    academic_results.append(repo_info)
                    print(f" {item['full_name']} - {item['stargazers_count']} stars")
                    
            time.sleep(1)
            
        except Exception as e:
            print(f"  Erro em {term}: {e}")
            continue
    
    return academic_results

def criar_graficos_comparativos(mlops_repos, academic_repos):
    """Cria gráficos comparativos entre MLOps e Acadêmicos"""
    
    print(" Criando visualizações...")
    
    # Criar DataFrames
    df_mlops = pd.DataFrame(mlops_repos)
    df_academic = pd.DataFrame(academic_repos)
    
    # 1. GRÁFICO DE BARRAS - COMPARAÇÃO DE STARS
    plt.figure(figsize=(14, 8))
    
    # Preparar dados
    mlops_top = df_mlops.nlargest(10, 'stars')
    academic_top = df_academic.nlargest(10, 'stars')
    
    plt.subplot(1, 2, 1)
    bars1 = plt.barh(mlops_top['repo_name'], mlops_top['stars'], color='skyblue')
    plt.xlabel('Número de Stars')
    plt.title('Top 10 Repositórios MLOps')
    plt.gca().invert_yaxis()
    
    # Adicionar valores nas barras
    for bar in bars1:
        width = bar.get_width()
        plt.text(width + 100, bar.get_y() + bar.get_height()/2, f'{width:,.0f}', 
                ha='left', va='center', fontsize=9)
    
    plt.subplot(1, 2, 2)
    bars2 = plt.barh(academic_top['repo_name'], academic_top['stars'], color='lightgreen')
    plt.xlabel('Número de Stars')
    plt.title('Top 10 Repositórios Acadêmicos')
    plt.gca().invert_yaxis()
    
    for bar in bars2:
        width = bar.get_width()
        plt.text(width + 100, bar.get_y() + bar.get_height()/2, f'{width:,.0f}', 
                ha='left', va='center', fontsize=9)
    
    plt.tight_layout()
    plt.savefig('comparacao_stars.png', dpi=300, bbox_inches='tight')
    print(" Gráfico 1 salvo: comparacao_stars.png")
    
    # 2. GRÁFICO DE PIZZA - DISTRIBUIÇÃO
    plt.figure(figsize=(12, 6))
    
    categories = ['MLOps', 'Acadêmicos']
    counts = [len(mlops_repos), len(academic_repos)]
    avg_stars = [
        df_mlops['stars'].mean() if len(mlops_repos) > 0 else 0,
        df_academic['stars'].mean() if len(academic_repos) > 0 else 0
    ]
    
    plt.subplot(1, 2, 1)
    plt.pie(counts, labels=categories, autopct='%1.1f%%', colors=['skyblue', 'lightgreen'])
    plt.title('Distribuição de Repositórios')
    
    plt.subplot(1, 2, 2)
    bars = plt.bar(categories, avg_stars, color=['skyblue', 'lightgreen'])
    plt.ylabel('Média de Stars')
    plt.title('Média de Stars por Categoria')
    
    # Adicionar valores nas barras
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 1000,
                f'{height:,.0f}', ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig('distribuicao.png', dpi=300, bbox_inches='tight')
    print(" Gráfico 2 salvo: distribuicao.png")
    
    # 3. GRÁFICO DE DISPERSÃO - STARS vs FORKS (apenas MLOps)
    if len(mlops_repos) > 0 and 'forks' in df_mlops.columns:
        plt.figure(figsize=(10, 6))
        plt.scatter(df_mlops['stars'], df_mlops['forks'], alpha=0.6, s=100)
        
        # Adicionar labels
        for i, row in df_mlops.iterrows():
            plt.annotate(row['repo_name'].split('/')[1], 
                        (row['stars'], row['forks']),
                        xytext=(5, 5), textcoords='offset points',
                        fontsize=8, alpha=0.8)
        
        plt.xlabel('Stars')
        plt.ylabel('Forks')
        plt.title('Relação Stars vs Forks (MLOps)')
        plt.grid(True, alpha=0.3)
        plt.savefig('stars_vs_forks.png', dpi=300, bbox_inches='tight')
        print(" Gráfico 3 salvo: stars_vs_forks.png")
    
    # 4. GRÁFICO DE LINHA - EVOLUÇÃO TEMPORAL (simulado)
    plt.figure(figsize=(12, 6))
    
    # Dados simulados para exemplo
    anos = [2018, 2019, 2020, 2021, 2022, 2023]
    mlops_growth = [100, 300, 800, 1500, 3000, 6000]  # Crescimento aproximado
    academic_growth = [500, 1200, 2500, 4000, 6500, 9000]  # Crescimento aproximado
    
    plt.plot(anos, mlops_growth, marker='o', linewidth=2, label='MLOps')
    plt.plot(anos, academic_growth, marker='s', linewidth=2, label='Acadêmicos')
    plt.xlabel('Ano')
    plt.ylabel('Popularidade (estimada)')
    plt.title('Crescimento do Ecossistema (2018-2023)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig('crescimento_temporal.png', dpi=300, bbox_inches='tight')
    print(" Gráfico 4 salvo: crescimento_temporal.png")
    
    plt.close('all')  # Fechar todas as figuras

def comparar_resultados(mlops_repos, academic_repos):
    """Compara repositórios MLOps vs Acadêmicos"""
    
    print("=" * 70)
    print("COMPARAÇÃO: MLOps vs ACADÊMICOS")
    print("=" * 70)
    
    df_mlops = pd.DataFrame(mlops_repos)
    df_academic = pd.DataFrame(academic_repos)
    
    print(f"TOTAL DE REPOSITÓRIOS:")
    print(f"   MLOps: {len(mlops_repos)} repositórios")
    print(f"   Acadêmicos: {len(academic_repos)} repositórios")
    
    if len(mlops_repos) > 0:
        avg_stars_mlops = df_mlops['stars'].mean()
        print(f"   Média de stars MLOps: {avg_stars_mlops:,.0f}")
    
    if len(academic_repos) > 0:
        avg_stars_academic = df_academic['stars'].mean()
        print(f"   Média de stars Acadêmicos: {avg_stars_academic:,.0f}")
    
    # Criar gráficos
    criar_graficos_comparativos(mlops_repos, academic_repos)
    
    # Salvar resultados
    resultados_comparativos = {
        'mlops_repositories': mlops_repos,
        'academic_repositories': academic_repos,
        'comparison_date': datetime.now().isoformat(),
        'statistics': {
            'total_mlops': len(mlops_repos),
            'total_academic': len(academic_repos),
            'avg_stars_mlops': avg_stars_mlops if len(mlops_repos) > 0 else 0,
            'avg_stars_academic': avg_stars_academic if len(academic_repos) > 0 else 0
        }
    }
    
    with open('comparacao_mlops_vs_academicos.json', 'w', encoding='utf-8') as f:
        json.dump(resultados_comparativos, f, indent=2, ensure_ascii=False)
    
    print(f"\n Comparação salva em: comparacao_mlops_vs_academicos.json")
    
    return resultados_comparativos

def analisar_diferencas(mlops_repos, academic_repos):
    """Análise das diferenças entre MLOps e Acadêmicos"""
    
    print("=" * 70)
    print("ANÁLISE DAS DIFERENÇAS")
    print("=" * 70)
    
    padroes_mlops = ['deployment', 'pipeline', 'serving', 'production', 'workflow']
    padroes_academic = ['research', 'learning', 'model', 'algorithm', 'paper']
    
    mlops_count = 0
    academic_count = 0
    
    for repo in mlops_repos:
        if any(pattern in (repo.get('description') or '').lower() for pattern in padroes_mlops):
            mlops_count += 1
    
    for repo in academic_repos:
        if any(pattern in (repo.get('description') or '').lower() for pattern in padroes_academic):
            academic_count += 1
    
    print(f" PADRÕES NAS DESCRIÇÕES:")
    print(f"   MLOps: {mlops_count}/{len(mlops_repos)} repos mencionam produção")
    print(f"   Acadêmicos: {academic_count}/{len(academic_repos)} repos mencionam pesquisa")
    
    # Gráfico de padrões
    plt.figure(figsize=(10, 6))
    categories = ['MLOps', 'Acadêmicos']
    pattern_counts = [mlops_count, academic_count]
    total_counts = [len(mlops_repos), len(academic_repos)]
    percentages = [mlops_count/len(mlops_repos)*100 if len(mlops_repos) > 0 else 0, 
                  academic_count/len(academic_repos)*100 if len(academic_repos) > 0 else 0]
    
    bars = plt.bar(categories, percentages, color=['skyblue', 'lightgreen'])
    plt.ylabel('Percentual (%)')
    plt.title('Percentual de Repositórios com Padrões Específicos')
    
    for bar, percentage in zip(bars, percentages):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 1,
                f'{percentage:.1f}%', ha='center', va='bottom')
    
    plt.savefig('padroes_descricao.png', dpi=300, bbox_inches='tight')
    print("Gráfico 5 salvo: padroes_descricao.png")
    plt.close()

def main():
    """Executa pesquisa comparativa completa com gráficos"""
    
    print(" INICIANDO PESQUISA COMPARATIVA COM GRÁFICOS")
    print("=" * 60)
    
    if not testar_token():
        print(" Token inválido. A pesquisa não pode continuar.")
        return
    
    print("=" * 60)
    
    # Buscar dados
    print("\n1.   BUSCANDO REPOSITÓRIOS MLOps...")
    mlops_repos = search_mlops_ecosystem()
    
    print("\n2.  BUSCANDO REPOSITÓRIOS ACADÊMICOS...")
    academic_repos = search_academic_repos()
    
    # Comparar e criar gráficos
    print("\n3.  COMPARANDO E CRIANDO GRÁFICOS...")
    comparacao = comparar_resultados(mlops_repos, academic_repos)
    
    print("\n4. ANALISANDO DIFERENÇAS...")
    analisar_diferencas(mlops_repos, academic_repos)
    
    print(f"\n PESQUISA CONCLUÍDA!")
    print(f" Gráficos salvos:")
    print(f"   • comparacao_stars.png")
    print(f"   • distribuicao.png") 
    print(f"   • stars_vs_forks.png")
    print(f"   • crescimento_temporal.png")
    print(f"   • padroes_descricao.png")
    print(f" Dados salvos: comparacao_mlops_vs_academicos.json")

if __name__ == "__main__":
    main()

def search_mlops_ecosystem():
    """Busca os principais repositórios de MLOps - """
    
    famous_mlops_repos = [
        'kubeflow/kubeflow',
        'mlflow/mlflow', 
        'feast-dev/feast',
        'tensorflow/tfx',
        'netflix/metaflow',
        'lyft/flyte',
        'bentoml/BentoML',
        'seldonio/seldon-core'
    ]
    
    results = []
    
    print(" Buscando repositórios conhecidos de MLOps...")
    
    for repo_name in famous_mlops_repos:
        try:
            url = f"https://api.github.com/repos/{repo_name}"
            response = requests.get(url, headers=HEADERS)
            
            if response.status_code == 200:
                item = response.json()
                repo_info = {
                    'repo_name': item['full_name'],
                    'description': item['description'],
                    'url': item['html_url'],
                    'stars': item['stargazers_count'],
                    'forks': item['forks_count'],
                    'updated_at': item['updated_at'],
                    'organization': item['owner']['login']
                }
                results.append(repo_info)
                print(f" {item['full_name']} - {item['stargazers_count']} stars")
                if item['description']:
                    print(f"    {item['description']}")
                print("---")
                
            elif response.status_code == 404:
                print(f" Repositório não encontrado: {repo_name}")
            else:
                print(f"  Erro {response.status_code} em {repo_name}")
            
            time.sleep(1)  # Respeitar rate limiting
            
        except Exception as e:
            print(f" Erro em {repo_name}: {e}")
    
    return results

def search_github_discussions():
    """Busca discussões sobre MLOps em Big Techs"""
    
    discussions = []
    
    # Termos de busca que FUNCIONAM
    search_queries = [
        'mlops platform',
        'kubeflow deployment',
        'mlflow tracking',
        'machine learning infrastructure',
        'model deployment',
        'feature store'
    ]
    
    print(" Buscando discussões sobre MLOps...")
    
    for query in search_queries:
        try:
            search_url = f"https://api.github.com/search/issues?q={query}+in:title,body&sort=updated&order=desc&per_page=3"
            response = requests.get(search_url, headers=HEADERS)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('total_count', 0) > 0:
                    print(f" '{query}': {data['total_count']} discussões")
                    
                    for item in data.get('items', [])[:2]:
                        discussion = {
                            'query': query,
                            'title': item['title'],
                            'url': item['html_url'],
                            'repository': item['repository_url'].split('/')[-1],
                            'created_at': item['created_at']
                        }
                        discussions.append(discussion)
                        print(f"    {item['title'][:60]}...")
                        print(f"    {item['repository_url'].split('/')[-1]}")
                else:
                    print(f" '{query}': 0 resultados")
            
            time.sleep(1)
            
        except Exception as e:
            print(f"  Erro na busca '{query}': {e}")
    
    return discussions

def search_github_mlops_topics():
    """Busca por tópicos MLOps"""
    
    mlops_topics = [
        'mlops', 'machine-learning', 'data-science',
        'kubeflow', 'mlflow', 'model-deployment'
    ]
    
    results = []
    
    print(" Buscando por tópicos MLOps...")
    
    for topic in mlops_topics:
        try:
            url = f"https://api.github.com/search/repositories?q=topic:{topic}&sort=stars&order=desc&per_page=5"
            response = requests.get(url, headers=HEADERS)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('total_count', 0) > 0:
                    print(f" Tópico '{topic}': {data['total_count']} repositórios")
                    
                    for item in data.get('items', [])[:3]:
                        repo_info = {
                            'topic': topic,
                            'repo_name': item['full_name'],
                            'description': item['description'],
                            'url': item['html_url'],
                            'stars': item['stargazers_count'],
                            'topics': item.get('topics', [])
                        }
                        results.append(repo_info)
                        print(f"    {item['full_name']} - {item['stargazers_count']} stars")
                        if item['description']:
                            print(f"      {item['description'][:70]}...")
            
            time.sleep(1)
            
        except Exception as e:
            print(f"  Erro no tópico '{topic}': {e}")
    
    return results

def main():
    """Executa pesquisa """
    
    print(" INICIANDO PESQUISA MLOps NO GITHUB")
    print("=" * 60)
    
    # Primeiro testar o token
    if not testar_token():
        print("Token inválido. A pesquisa não pode continuar.")
        return
    
    print("=" * 60)
    
    # 1. Busca repositórios conhecidos
    mlops_ecosystem = search_mlops_ecosystem()
    
    # 2. Busca por tópicos
    mlops_topics = search_github_mlops_topics()
    
    # 3. Busca discussões
    discussions = search_github_discussions()
    
    # Salvar resultados
    resultados = {
        'ecosystem': mlops_ecosystem,
        'topics': mlops_topics,
        'discussions': discussions,
        'timestamp': datetime.now().isoformat(),
        'observacao': 'Big Techs usam MLOps internamente em repositórios privados'
    }
    
    with open('mlops_results_final.json', 'w', encoding='utf-8') as f:
        json.dump(resultados, f, indent=2, ensure_ascii=False)
    
    print(f"\n PESQUISA CONCLUÍDA!")
    print(f"Repositórios conhecidos: {len(mlops_ecosystem)}")
    print(f"Tópicos MLOps: {len(mlops_topics)}")
    print(f"Discussões: {len(discussions)}")
    print(" Resultados salvos em: mlops_results_final.json")
    
    # Mostrar resumo
    if mlops_ecosystem:
        print(f"\n REPOSITÓRIOS ENCONTRADOS:")
        for repo in mlops_ecosystem:
            print(f"   - {repo['repo_name']} ({repo['stars']} stars)")

if __name__ == "__main__":
    main()