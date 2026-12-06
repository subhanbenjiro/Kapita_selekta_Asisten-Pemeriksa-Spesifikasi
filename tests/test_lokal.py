"""Uji logika lokal TANPA model. Teks di bawah FIKTIF (KOMPONEN-X), hanya fixture uji, bukan data datasheet."""
import json
import pytest
from src import agent, pipeline, rag, schema, tools

TEKS = "Absolute Maximum Ratings\nSupply voltage VDD  -0.3 to 4.0 V\nRecommended operating VDD 3.0 to 3.6 V"
CH = {"id": "c0001", "komponen": "KOMPONEN-X", "dokumen": "Fiktif", "jenis": "datasheet", "halaman": 1, "bagian": "Ratings", "teks": TEKS}
RET = rag.Retriever([CH, {**CH, "id": "c0002", "komponen": "KOMPONEN-Y", "teks": "Pin description\nGPIO output current 12 mA"}])


def hasil(**kw):
    h = {"komponen": "KOMPONEN-X", "parameter": "VDD", "jenis_nilai": "abs_max", "nilai": 4.0, "satuan": "V",
         "kondisi": None, "bukti": "Supply voltage VDD -0.3 to 4.0 V", "rujukan": [{"chunk_id": "c0001", "halaman": 1}]}
    h.update(kw)
    return {"status": "BERHASIL", "pesan": "ok", "hasil": [h]}


def test_lolos():
    assert schema.validasi(hasil(), {"c0001": TEKS}) == []


def test_bukti_parafrase_ditolak():
    assert schema.validasi(hasil(bukti="maksimum 4 V"), {"c0001": TEKS})


def test_nilai_tak_ada_di_bukti():
    assert any("tidak muncul di bukti" in g for g in schema.validasi(hasil(nilai=5.0), {"c0001": TEKS}))


def test_rujukan_bukan_chunk_terambil():
    assert schema.validasi(hasil(rujukan=[{"chunk_id": "c9999", "halaman": 1}]), {"c0001": TEKS})


def test_enum_tertutup():
    assert schema.validasi(hasil(jenis_nilai="maksimum"), {"c0001": TEKS})
    assert schema.validasi(hasil(satuan="volt"), {"c0001": TEKS})


def test_status_penolakan_tak_boleh_ada_nilai():
    k = hasil()
    k["status"] = "TIDAK_ADA_DI_SUMBER"
    assert schema.validasi(k, {"c0001": TEKS})


def test_pembagi_tegangan_contoh_tangan():
    assert tools.hitung_pembagi_tegangan(5, 10000, 20000)["vout"] == pytest.approx(3.3333, abs=1e-3)


def test_tool_error_bukan_hasil_kosong():
    assert "error" in tools.hitung_anggaran_arus([])
    assert "error" in tools.hitung_anggaran_arus([1, None])
    assert "error" in tools.cek_batas("x", 3, "abs_max")
    assert tools.cek_batas(3.3, 3.6, "abs_max")["lulus"] is True
    assert tools.cek_batas(5, 4.0, "abs_max")["lulus"] is False


def test_simpan_butuh_persetujuan(tmp_path, monkeypatch):
    from src import config
    monkeypatch.setattr(config, "DRAF_DIR", tmp_path)
    assert "error" in tools.simpan_ringkasan_desain("a", "isi", lambda n, i: False)
    assert not list(tmp_path.iterdir())
    assert "tersimpan" in tools.simpan_ringkasan_desain("a", "isi", lambda n, i: True)
    assert "error" in tools.simpan_ringkasan_desain("a", "isi", lambda n, i: True)  # tidak menimpa


def test_pra_periksa_luar_lingkup_tanpa_panggil_model():
    def terlarang(*a):
        raise AssertionError("model tidak boleh dipanggil")
    assert pipeline.jawab("rancang catu daya dari 220 V AC", RET, llm_fn=terlarang)["status"] == "DITOLAK"
    assert pipeline.jawab("   ", RET, llm_fn=terlarang)["status"] == "PERLU_KLARIFIKASI"


def test_tanpa_chunk_mirip_tidak_jatuh_ke_model():
    def terlarang(*a):
        raise AssertionError("model tidak boleh dipanggil")
    assert pipeline.jawab("kuantum gravitasi zebra", RET, llm_fn=terlarang)["status"] == "TIDAK_ADA_DI_SUMBER"


def test_ulang_sekali_lalu_gagal(tmp_path, monkeypatch):
    from src import config
    monkeypatch.setattr(config, "GAGAL_LOG", tmp_path / "gagal.jsonl")
    n = {"i": 0}

    def buruk(sistem, isi):
        n["i"] += 1
        return json.dumps(hasil(bukti="karangan"))
    r = pipeline.jawab("supply voltage VDD KOMPONEN-X", RET, llm_fn=buruk)
    assert r["status"] == "GAGAL_VALIDASI" and n["i"] == 2 and (tmp_path / "gagal.jsonl").exists()


def test_jawaban_valid_lolos():
    r = pipeline.jawab("supply voltage VDD KOMPONEN-X", RET, llm_fn=lambda s, i: json.dumps(hasil()))
    assert r["status"] == "BERHASIL"


def test_agen_pra_periksa_tanpa_panggil_model(monkeypatch):
    def terlarang(*a, **k):
        raise AssertionError("model tidak boleh dipanggil")
    monkeypatch.setattr(agent.llm, "panggil", terlarang)
    teks, terambil = agent.jalankan_agen("rancang catu daya dari 220 V AC lalu simpan", RET)
    assert json.loads(teks)["status"] == "DITOLAK" and terambil == {}
    teks, _ = agent.jalankan_agen("   ", RET)
    assert json.loads(teks)["status"] == "PERLU_KLARIFIKASI"


class _Blok:
    def __init__(self, **kw):
        self.__dict__.update(kw)


def test_agen_permintaan_sah_tetap_sampai_ke_model(monkeypatch):
    n = {"i": 0}

    def tiruan(sistem, pesan, tools=None, label=""):
        n["i"] += 1
        return _Blok(stop_reason="end_turn", content=[_Blok(type="text", text="selesai")])
    monkeypatch.setattr(agent.llm, "panggil", tiruan)
    teks, _ = agent.jalankan_agen("supply voltage VDD KOMPONEN-X", RET)
    assert teks == "selesai" and n["i"] == 1


def test_agen_berhenti_di_batas_langkah(monkeypatch):
    from src import config
    n = {"i": 0}

    def berputar(sistem, pesan, tools=None, label=""):
        n["i"] += 1
        return _Blok(stop_reason="tool_use", content=[
            _Blok(type="tool_use", id=f"t{n['i']}", name="cek_batas", input={"nilai": 3.3, "batas": 3.6, "jenis": "abs_max"})])
    monkeypatch.setattr(agent.llm, "panggil", berputar)
    teks, _ = agent.jalankan_agen("supply voltage VDD KOMPONEN-X", RET)
    assert json.loads(teks)["status"] == "GAGAL_VALIDASI" and n["i"] == config.MAKS_LANGKAH_AGEN


def test_perluas_kueri_menambah_padanan_inggris():
    q = rag.perluas_kueri("Berapa tegangan catu absolut maksimum?")
    assert q.startswith("Berapa tegangan catu absolut maksimum?")
    for kata in ("voltage", "supply", "absolute", "maximum"):
        assert kata in q
    assert rag.perluas_kueri("ESP32 GPIO") == "ESP32 GPIO"


def test_kueri_indonesia_mengambil_chunk_inggris():
    abs_ = {"id": "c0010", "komponen": "X", "dokumen": "X datasheet", "jenis": "datasheet", "halaman": 4, "bagian": "Absolute Maximum Ratings",
            "teks": "Absolute Maximum Ratings\nSupply voltage VDD to GND 7 V"}
    lain = {**abs_, "id": "c0011", "bagian": "Pin description", "teks": "Pin description\nSDA is the serial data line of the I2C interface"}
    ret = rag.Retriever([lain, abs_])
    hasil = ret.cari("Berapa tegangan catu absolut maksimum?", top_n=1)
    assert hasil[0][0]["id"] == "c0010"
