"""체인 설정 및 관련 정보"""

SUPPORTED_CHAINS = {
    'monad': {
        'name': 'Monad',
        'ticker': '$MONAD',
        'keywords': ['monad', 'parallel evm', 'keone hon', 'monadlabs'],
        'reddit_subs': ['cryptocurrency', 'ethfinance', 'CryptoTechnology'],
        'x_accounts': ['monad_xyz', 'keoneHD']
    },
    'allora': {
        'name': 'Allora Network',
        'ticker': '$ALLO',
        'keywords': ['allora', 'alloranetwork', 'decentralized ai', 'ai inference'],
        'reddit_subs': ['cryptocurrency', 'artificial', 'MachineLearning'],
        'x_accounts': ['AlloraNetwork']
    },
    'sonic': {
        'name': 'Sonic',
        'ticker': '$SONIC',
        'keywords': ['sonic', 'sonic labs', 'soniclabs', 'fantom'],
        'reddit_subs': ['gamefi', 'cryptocurrency', 'FantomFoundation'],
        'x_accounts': ['SonicLabs']
    },
    'mira': {
        'name': 'Mira Network',
        'ticker': '$MIRA',
        'keywords': ['mira', 'mira protocol', 'mira network'],
        'reddit_subs': ['defi', 'cryptocurrency', 'CryptoMoonShots'],
        'x_accounts': ['Mira_Network']
    },
    'theo': {
        'name': 'Theo Network',
        'ticker': '$THEO',
        'keywords': ['theo', 'theo network', 'theonetwork'],
        'reddit_subs': ['cryptocurrency', 'defi', 'CryptoTechnology'],
        'x_accounts': ['Theo_Network']
    }
}

LENGTH_CONFIGS = {
    'short': {
        'min_chars': 100,
        'max_chars': 150,
        'style': 'concise',
        'max_tokens': 50
    },
    'medium': {
        'min_chars': 200,
        'max_chars': 280,
        'style': 'balanced',
        'max_tokens': 100
    },
    'long': {
        'min_chars': 350,
        'max_chars': 400,
        'style': 'detailed',
        'max_tokens': 150
    }
}

TYPE_CONFIGS = {
    'analysis': {
        'tone': 'professional',
        'include_data': True,
        'hashtags': {'min': 2, 'max': 3},
        'emoji_allowed': False
    },
    'humor': {
        'tone': 'casual',
        'include_memes': True,
        'hashtags': {'min': 1, 'max': 2},
        'emoji_allowed': True
    }
}

# Kaito YAP 최적화 키워드
YAP_OPTIMIZATION_KEYWORDS = [
    'breaking', 'analysis', 'insight', 'trend', 'update',
    'research', 'data', 'metrics', 'performance', 'adoption'
]
