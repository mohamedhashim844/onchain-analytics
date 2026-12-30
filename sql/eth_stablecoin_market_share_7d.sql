-- Daily Ethereum transfer volume and market share for USDC, USDT, and DAI (last 7 complete days)
WITH daily_volume AS (
  SELECT
    DATE(block_timestamp) AS tx_date,
    CASE token_address
      WHEN '0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48' THEN 'USDC'
      WHEN '0xdac17f958d2ee523a2206206994597c13d831ec7' THEN 'USDT'
      WHEN '0x6b175474e89094c44da98b954eedeac495271d0f' THEN 'DAI'
    END AS stablecoin,
    SUM(
      CASE token_address
        WHEN '0x6b175474e89094c44da98b954eedeac495271d0f' THEN SAFE_CAST(value AS FLOAT64) / 1e18
        ELSE SAFE_CAST(value AS FLOAT64) / 1e6
      END
    ) AS volume_usd,
    COUNT(*) AS transfer_count
  FROM `bigquery-public-data.crypto_ethereum.token_transfers`
  WHERE block_timestamp >= TIMESTAMP_SUB(TIMESTAMP(CURRENT_DATE()), INTERVAL 7 DAY)
    AND DATE(block_timestamp) < CURRENT_DATE()
    AND token_address IN (
      '0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48',
      '0xdac17f958d2ee523a2206206994597c13d831ec7',
      '0x6b175474e89094c44da98b954eedeac495271d0f'
    )
  GROUP BY tx_date, stablecoin
)
SELECT
  tx_date,
  stablecoin,
  ROUND(volume_usd / 1e9, 2) AS volume_usd_b,
  transfer_count,
  ROUND(
    volume_usd / SUM(volume_usd) OVER (PARTITION BY tx_date) * 100,
    2
  ) AS market_share_pct
FROM daily_volume
ORDER BY tx_date DESC, volume_usd DESC;
