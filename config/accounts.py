"""분석할 X 계정 목록"""

# 체인별 영향력 있는 계정들
INFLUENCER_ACCOUNTS = {
    'monad': [
        'monad_xyz',
        'keoneHD',
        'eugenechung_',
        'MonadDevs'
    ],
    'allora': [
        'AlloraNetwork',
        'AlloraLabs'
    ],
    'sonic': [
        'SonicLabs',
        'AndreCronjeTech'
    ],
    'mira': [
        'Mira_Network'
    ],
    'theo': [
        'Theo_Network'
    ]
}

# 일반 크립토 인플루언서 (모든 체인 관련 트렌드 파악용)
GENERAL_CRYPTO_ACCOUNTS = [
    'VitalikButerin',
    'sassal0x',
    'TheBlock__',
    'Cointelegraph',
    'CoinDesk'
]

# 분석할 최대 포스트 수
MAX_POSTS_PER_ACCOUNT = 5
MAX_ACCOUNT_ANALYSIS_DEPTH = 5  # 최근 5개 계정까지 깊이 분석
