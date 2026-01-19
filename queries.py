import pandas as pd

def omzet_bersih(engine):
    query = """
    WITH penjualan AS (
        SELECT DATE(p.tanggal) tgl,
               SUM(d.qty * d.harga_jual) omzet
        FROM penjualan p
        JOIN penjualan_detail d ON p.id = d.penjualan_id
        WHERE p.status='SUKSES'
        GROUP BY DATE(p.tanggal)
    ),
    retur AS (
        SELECT DATE(r.tanggal) tgl,
               SUM(rd.qty * rd.harga_jual) retur
        FROM retur_penjualan r
        JOIN retur_penjualan_detail rd ON r.id = rd.retur_id
        GROUP BY DATE(r.tanggal)
    )
    SELECT
        p.tgl,
        p.omzet - COALESCE(r.retur,0) AS omzet_bersih
    FROM penjualan p
    LEFT JOIN retur r ON p.tgl = r.tgl
    ORDER BY p.tgl;
    """
    return pd.read_sql(query, engine)


def laba_kotor(engine):
    query = """
    WITH omzet AS (
        SELECT DATE(p.tanggal) tgl,
               SUM(d.qty * d.harga_jual) omzet
        FROM penjualan p
        JOIN penjualan_detail d ON p.id = d.penjualan_id
        WHERE p.status='SUKSES'
        GROUP BY DATE(p.tanggal)
    ),
    hpp AS (
        SELECT DATE(p.tanggal) tgl,
               SUM(d.qty * b.harga_beli) hpp
        FROM penjualan p
        JOIN penjualan_detail d ON p.id = d.penjualan_id
        JOIN barang b ON d.barang_id = b.id
        WHERE p.status='SUKSES'
        GROUP BY DATE(p.tanggal)
    )
    SELECT
        o.tgl,
        o.omzet,
        h.hpp,
        (o.omzet - h.hpp) laba_kotor
    FROM omzet o
    JOIN hpp h ON o.tgl = h.tgl
    ORDER BY o.tgl;
    """
    return pd.read_sql(query, engine)


def margin_per_barang(engine):
    query = """
    SELECT
        b.nama_barang,
        SUM(d.qty) qty,
        SUM(d.qty * d.harga_jual) penjualan,
        SUM(d.qty * b.harga_beli) hpp,
        SUM(d.qty * d.harga_jual) - SUM(d.qty * b.harga_beli) laba,
        ROUND(
            (SUM(d.qty * d.harga_jual) - SUM(d.qty * b.harga_beli))
            * 100.0 / SUM(d.qty * d.harga_jual), 2
        ) margin_persen
    FROM penjualan_detail d
    JOIN penjualan p ON d.penjualan_id = p.id
    JOIN barang b ON d.barang_id = b.id
    WHERE p.status='SUKSES'
    GROUP BY b.id
    ORDER BY margin_persen ASC;
    """
    return pd.read_sql(query, engine)
