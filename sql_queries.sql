-- ============================================
-- CODE SQL POUR VOIR VOS DONNÉES CRYPTO
-- ============================================

-- 1. VOIR TOUTES LES DONNÉES (10 premières lignes)
SELECT * 
FROM crypto_data 
LIMIT 10;

-- 2. VOIR DERNIERS PRIX DE CHAQUE CRYPTO
SELECT 
    crypto_id,
    date,
    price,
    market_cap,
    volume
FROM crypto_data
WHERE date = (SELECT MAX(date) FROM crypto_data)
ORDER BY market_cap DESC;

-- 3. BITCOIN SEULEMENT
SELECT 
    date,
    open,
    high,
    low,
    close,
    volume
FROM crypto_data
WHERE crypto_id = 'bitcoin'
ORDER BY date DESC
LIMIT 30;

-- 4. ETHEREUM SEULEMENT
SELECT 
    date,
    price,
    market_cap,
    volume
FROM crypto_data
WHERE crypto_id = 'ethereum'
ORDER BY date DESC
LIMIT 30;

-- 5. TOUTES LES CRYPTOS - DERNIÈRE SEMAINE
SELECT 
    crypto_id,
    date,
    price,
    volume
FROM crypto_data
WHERE date >= DATEADD(day, -7, CURRENT_DATE())
ORDER BY crypto_id, date DESC;

-- 6. TOP 5 CRYPTOS PAR PRIX
SELECT 
    crypto_id,
    AVG(price) as prix_moyen,
    MAX(price) as prix_max,
    MIN(price) as prix_min
FROM crypto_data
GROUP BY crypto_id
ORDER BY prix_moyen DESC
LIMIT 5;

-- 7. COMPTER LES LIGNES PAR CRYPTO
SELECT 
    crypto_id,
    COUNT(*) as nombre_lignes,
    MIN(date) as premiere_date,
    MAX(date) as derniere_date
FROM crypto_data
GROUP BY crypto_id
ORDER BY crypto_id;

-- 8. VOLUMES DE TRADING
SELECT 
    crypto_id,
    date,
    volume,
    market_cap
FROM crypto_data
WHERE date = (SELECT MAX(date) FROM crypto_data)
ORDER BY volume DESC;

-- 9. ÉVOLUTION BITCOIN (Derniers 10 jours)
SELECT 
    date,
    open as ouverture,
    high as plus_haut,
    low as plus_bas,
    close as cloture,
    ROUND(((close - open) / open * 100), 2) as variation_pct
FROM crypto_data
WHERE crypto_id = 'bitcoin'
ORDER BY date DESC
LIMIT 10;

-- 10. TOUTES LES CRYPTOS DISPONIBLES
SELECT DISTINCT crypto_id
FROM crypto_data
ORDER BY crypto_id;

-- 11. STATISTIQUES GLOBALES
SELECT 
    COUNT(*) as total_lignes,
    COUNT(DISTINCT crypto_id) as nombre_cryptos,
    MIN(date) as date_debut,
    MAX(date) as date_fin
FROM crypto_data;

-- 12. PRIX MIN/MAX DE CHAQUE CRYPTO
SELECT 
    crypto_id,
    ROUND(MIN(price), 2) as prix_minimum,
    ROUND(MAX(price), 2) as prix_maximum,
    ROUND(AVG(price), 2) as prix_moyen
FROM crypto_data
GROUP BY crypto_id
ORDER BY prix_moyen DESC;
