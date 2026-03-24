"""
Shared fixtures for health-supplements test suite.
Fixtures use real response shapes captured from live foodsafetykorea.go.kr
API calls on 2026-03-23 with the "sample" key.
"""
import json
import pytest
from pathlib import Path


# ── Real API response shapes (captured 2026-03-23) ────────────────────────────

SAMPLE_I2710_RESPONSE = {
    "I2710": {
        "total_count": "5",
        "row": [
            {
                "PRIMARY_FNCLTY": "배변활동 원활에 도움을 줄 수 있음",
                "SKLL_IX_IRDNT_RAWMTRL": "아라비아검(아카시아검)에서 추출",
                "LAST_UPDT_DTM": "20200820",
                "CRET_DTM": "20080922",
                "PRDCT_NM": "아라비아검(아카시아검)",
                "IFTKN_ATNT_MATR_CN": "바나나 충분한 물과 함께 섭취할 것 (액상제품)",
                "INTK_MEMO": "",
                "DAY_INTK_LOWLIMIT": "19.99",
                "DAY_INTK_HIGHLIMIT": "20.01",
                "INTK_UNIT": "g",
            },
            {
                "PRIMARY_FNCLTY": "(1) 어두운 곳에서 시각 적응을 위한 함유\n(2) 피부와 점막을 형성하고 기능을 유지하는데 필요",
                "SKLL_IX_IRDNT_RAWMTRL": "",
                "LAST_UPDT_DTM": "20210924",
                "CRET_DTM": "20080626",
                "PRDCT_NM": "베타카로틴",
                "IFTKN_ATNT_MATR_CN": "(1) 혈액응고 중 전문가와 상담할 것\n(2) 이상사례 발생 시 섭취를 중단하고 전문가와 상담할 것",
                "INTK_MEMO": "천연원료를 사용하여 제조가공 할 경우 1.26mg 이상(합성베타카로틴 예외)",
                "DAY_INTK_LOWLIMIT": "0.42",
                "DAY_INTK_HIGHLIMIT": "7",
                "INTK_UNIT": "mg",
            },
            {
                "PRIMARY_FNCLTY": "(1) 지방, 탄수화물, 단백질 대사에 필요",
                "SKLL_IX_IRDNT_RAWMTRL": "",
                "LAST_UPDT_DTM": "20210924",
                "CRET_DTM": "20080626",
                "PRDCT_NM": "비오틴",
                "IFTKN_ATNT_MATR_CN": "(1) 이상사례 발생 시 섭취를 중단하고 전문가와 상담할 것",
                "INTK_MEMO": "",
                "DAY_INTK_LOWLIMIT": "0.009",
                "DAY_INTK_HIGHLIMIT": "0.9",
                "INTK_UNIT": "mg",
            },
        ],
        "RESULT": {"MSG": "정상처리되었습니다.", "CODE": "INFO-000"},
    }
}

SAMPLE_I0030_RESPONSE = {
    "I0030": {
        "total_count": "44642",
        "row": [
            {
                "PRDLST_REPORT_NO": "200400150395",
                "SHAP": "",
                "PRMS_DT": "20040302",
                "LAST_UPDT_DTM": "20150522",
                "PRDT_SHAP_CD_NM": "캡슐",
                "LCNS_NO": "20040015039",
                "CRET_DTM": "20150522",
                "PRDLST_NM": "시에칼슘비타민",
                "IFTKN_ATNT_MATR_CN": "물과 함께 섭취하세요.",
                "BSSH_NM": "고려인삼과학주식회사",
                "STDR_STND": "1. 성상 : 농축시 경질캡슐로 이미, 이취가 없어야 합니다",
                "DISPOS": "분말모양의 농축 경질캡슐",
                "PRIMARY_FNCLTY": "①뼈 치아 형성에 필요②신경과 근육 기능 유지에 필요③정상적인 시각이고에 필요",
                "POG_DAYCNT": "제조일로부터 2년",
                "CSTDY_MTHD": "",
                "NTK_MTHD": "1일 3회, 1회2캡슐(250mg/1캡슐) 적정 때의 섭취에서 물과 함께 섭취",
                "RAWMTRL_NM": "저장칼슘(칼슘함유율20%이상), 비타민B1질산염, 비타민C(함유율 100%), 영양칼슘, 니코틴산(함유율 100%), 카제인포스포펩타이드(CPP)",
                "FRMLC_MTHD": "",
                "CHILD_CRTFC_YN": "N",
                "ETC_RAWMTRL_NM": "",
                "FRMLC_MTRQLT": "",
                "HIENG_LNTRT_DVS_NM": "",
                "PRODUCTION": "",
                "CAP_RAWMTRL_NM": "",
                "PRDLST_CDNM": "영양보충용",
                "INDUTY_CD_NM": "건강기능식품전문제조업",
                "INDIV_RAWMTRL_NM": "",
            }
        ],
        "RESULT": {"MSG": "정상처리되었습니다.", "CODE": "INFO-000"},
    }
}

SAMPLE_I0060_RESPONSE = {
    "I0060": {
        "total_count": "1600",
        "row": [
            {
                "PRSDNT_NM": "홍길동",
                "PRMS_DT": "20040201",
                "LCNS_NO": "20040015039",
                "INSTT_NM": "경기도",
                "BSSH_NM": "고려인삼과학주식회사",
                "TELNO": "031-000-0000",
                "ADDR": "경기도 성남시 분당구",
                "INDUTY_NM": "건강기능식품전문제조업",
            }
        ],
        "RESULT": {"MSG": "정상처리되었습니다.", "CODE": "INFO-000"},
    }
}

# I-0020: 건강기능식품 전문.벤처제조업인허가 현황 (replaces I0060)
SAMPLE_I0020_RESPONSE = {
    "I-0020": {
        "total_count": "1600",
        "row": [
            {
                "LCNS_NO": "20040015039",
                "BSSH_NM": "고려인삼과학주식회사",
                "PRSDNT_NM": "홍길동",
                "INDUTY_NM": "건강기능식품전문제조업",
                "PRMS_DT": "20040201",
                "TELNO": "031-000-0000",
                "LOCP_ADDR": "경기도 성남시 분당구",
            }
        ],
        "RESULT": {"MSG": "정상처리되었습니다.", "CODE": "INFO-000"},
    }
}

# I-0050: 건강기능식품 개별인정형 정보 (intake limits for 개별인정형 ingredients)
SAMPLE_I0050_RESPONSE = {
    "I-0050": {
        "total_count": "472",
        "row": [
            {
                "HF_FNCLTY_MTRAL_RCOGN_NO": "제2025-64",
                "DAY_INTK_LOWLIMIT": "300",
                "DAY_INTK_HIGHLIMIT": "900",
                "WT_UNIT": "mg",
                "RAWMTRL_NM": "마르멜로추출물",
                "IFTKN_ATNT_MATR_CN": "이상사례 발생 시 섭취를 중단하고 전문가와 상담할 것",
                "PRIMARY_FNCLTY": "관절건강에 도움을 줄 수 있음",
            }
        ],
        "RESULT": {"MSG": "정상처리되었습니다.", "CODE": "INFO-000"},
    }
}

# I-0040: 건강기능식품 기능성 원료인정현황 (approval records)
SAMPLE_I0040_RESPONSE = {
    "I-0040": {
        "total_count": "472",
        "row": [
            {
                "HF_FNCLTY_MTRAL_RCOGN_NO": "제2025-64",
                "PRMS_DT": "20250301",
                "BSSH_NM": "바이오벤처주식회사",
                "INDUTY_NM": "건강기능식품전문제조업",
                "ADDR": "서울시 강남구",
                "APLC_RAWMTRL_NM": "마르멜로추출물",
                "FNCLTY_CN": "관절건강에 도움을 줄 수 있음",
                "DAY_INTK_CN": "300mg ~ 900mg",
                "IFTKN_ATNT_MATR_CN": "이상사례 발생 시 섭취를 중단하고 전문가와 상담할 것",
            }
        ],
        "RESULT": {"MSG": "정상처리되었습니다.", "CODE": "INFO-000"},
    }
}

# C003: 건강기능식품 품목제조신고(원재료) — raw materials per product
SAMPLE_C003_RESPONSE = {
    "C003": {
        "total_count": "3",
        "row": [
            {
                "PRDLST_REPORT_NO": "200400260001",
                "SHAP": "캡슐",
                "PRMS_DT": "20040318",
                "LAST_UPDT_DTM": "2020/01/14 14:38:53",
                "PRDT_SHAP_CD_NM": "캡슐",
                "LCNS_NO": "20040001",
                "CRET_DTM": "2020/01/14 14:38:53",
                "PRDLST_NM": "테스트제품",
                "IFTKN_ATNT_MATR_CN": "섭취 시 주의사항",
                "BSSH_NM": "테스트업체",
                "STDR_STND": "성상, 비타민A",
                "DISPOS": "",
                "PRIMARY_FNCLTY": "눈 건강",
                "POG_DAYCNT": "24",
                "CSTDY_MTHD": "실온보관",
                "NTK_MTHD": "1일 1회, 1캡슐",
                "RAWMTRL_NM": "비타민A, 베타카로틴",
            }
        ],
        "RESULT": {"MSG": "정상처리되었습니다.", "CODE": "INFO-000"},
    }
}

# I1290: 건강기능식품판매업 registry
SAMPLE_I1290_RESPONSE = {
    "I1290": {
        "total_count": "2",
        "row": [
            {
                "PRSDNT_NM": "홍길동",
                "PRMS_DT": "20250115",
                "LCNS_NO": "2025-건판-0001",
                "INSTT_NM": "서울특별시",
                "BSSH_NM": "테스트판매업체",
                "TELNO": "02-1234-5678",
                "LOCP_ADDR": "서울특별시 강남구",
                "INDUTY_NM": "건강기능식품유통전문판매업",
            }
        ],
        "RESULT": {"MSG": "정상처리되었습니다.", "CODE": "INFO-000"},
    }
}

# I0470: 행정처분결과
SAMPLE_I0470_RESPONSE = {
    "I0470": {
        "total_count": "2",
        "row": [
            {
                "PRSDNT_NM": "홍길동",
                "LAST_UPDT_DTM": "2024/06/15",
                "LCNS_NO": "20040001",
                "DSPS_INSTTCD_NM": "식품의약품안전처",
                "LAWORD_CD_NM": "건강기능식품에 관한 법률",
                "DSPSDTLS_SEQ": "1",
                "VILTCN": "허위표시 광고",
                "ADDR": "서울특별시 서초구",
                "PUBLIC_DT": "20240615",
                "INDUTY_CD_NM": "건강기능식품전문제조업",
                "DSPS_DCSNDT": "20240610",
                "PRCSCITYPOINT_BSSHNM": "테스트업체",
                "DSPS_BGNDT": "20240615",
                "DSPS_TYPECD_NM": "영업정지",
                "DSPS_ENDDT": "20240715",
                "TELNO": "02-1234-5678",
                "DSPSCN": "영업정지 1개월",
            }
        ],
        "RESULT": {"MSG": "정상처리되었습니다.", "CODE": "INFO-000"},
    }
}

# I0490: 회수.판매중지 정보
SAMPLE_I0490_RESPONSE = {
    "I0490": {
        "total_count": "1",
        "row": [
            {
                "RTRVLPLANDOC_RTRVLMTHD": "소비자 반품",
                "PRDLST_CD": "0600",
                "RTRVLPRVNS": "기준 및 규격 부적합",
                "FRMLCUNIT": "180캡슐",
                "PRDLST_REPORT_NO": "200400260001",
                "CRET_DTM": "2024/01/15",
                "LCNS_NO": "20040001",
                "DISTBTMLMT": "2025/12/31",
                "PRDLST_TYPE": "건강기능식품",
                "ADDR": "서울특별시 서초구",
                "BRCDNO": "8801234567890",
                "IMG_FILE_PATH": "",
                "MNFDT": "2024/01/01",
                "PRDTNM": "테스트제품",
                "PRDLST_CD_NM": "건강기능식품",
                "TELNO": "02-1234-5678",
                "BSSHNM": "테스트업체",
                "RTRVLDSUSE_SEQ": "1",
                "RTRVL_GRDCD_NM": "1등급",
            }
        ],
        "RESULT": {"MSG": "정상처리되었습니다.", "CODE": "INFO-000"},
    }
}

SAMPLE_ERROR_RESPONSE = {
    "I0050": {
        "total_count": "0",
        "RESULT": {
            "MSG": "해당하는 서비스를 찾을 수 없습니다. 요청인자 중 SERVICE를 확인하십시오.",
            "CODE": "ERROR-310",
        },
    }
}

SAMPLE_EMPTY_RESPONSE = {
    "I2710": {
        "total_count": "0",
        "RESULT": {"MSG": "정상처리되었습니다.", "CODE": "INFO-000"},
    }
}


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_ingredient_response():
    return SAMPLE_I2710_RESPONSE


@pytest.fixture
def sample_product_response():
    return SAMPLE_I0030_RESPONSE


@pytest.fixture
def sample_license_response():
    return SAMPLE_I0060_RESPONSE


@pytest.fixture
def sample_manufacturer_response():
    return SAMPLE_I0020_RESPONSE


@pytest.fixture
def sample_indiv_ingredient_response():
    return SAMPLE_I0050_RESPONSE


@pytest.fixture
def sample_ingredient_approval_response():
    return SAMPLE_I0040_RESPONSE


@pytest.fixture
def sample_error_response():
    return SAMPLE_ERROR_RESPONSE


@pytest.fixture
def sample_empty_response():
    return SAMPLE_EMPTY_RESPONSE


@pytest.fixture
def sample_raw_material_response():
    return SAMPLE_C003_RESPONSE


@pytest.fixture
def sample_sales_registry_response():
    return SAMPLE_I1290_RESPONSE


@pytest.fixture
def sample_sanction_response():
    return SAMPLE_I0470_RESPONSE


@pytest.fixture
def sample_recall_response():
    return SAMPLE_I0490_RESPONSE


@pytest.fixture
def tmp_data_dir(tmp_path):
    """Temporary directory mimicking 01_Data/{raw,processed}/ structure."""
    raw = tmp_path / "raw"
    processed = tmp_path / "processed"
    for subdir in ("products", "ingredients", "licenses"):
        (raw / subdir).mkdir(parents=True)
    processed.mkdir()
    return tmp_path


@pytest.fixture
def raw_ingredient_pages(tmp_data_dir):
    """Write 2 pages of sample ingredient JSON into tmp raw/ingredients/."""
    raw_dir = tmp_data_dir / "raw" / "ingredients"
    for i, page_num in enumerate([1, 2]):
        page_data = {
            "I2710": {
                "total_count": "6",
                "row": [
                    {
                        "PRDCT_NM": f"원료{j + i*3}",
                        "SKLL_IX_IRDNT_RAWMTRL": "",
                        "PRIMARY_FNCLTY": f"기능성{j}",
                        "DAY_INTK_LOWLIMIT": str(j * 0.5),
                        "DAY_INTK_HIGHLIMIT": str(j * 1.0 + 1),
                        "INTK_UNIT": "mg",
                        "IFTKN_ATNT_MATR_CN": "",
                        "CRET_DTM": "20200101",
                        "LAST_UPDT_DTM": "20230101",
                        "INTK_MEMO": "",
                    }
                    for j in range(1, 4)
                ],
                "RESULT": {"MSG": "정상처리되었습니다.", "CODE": "INFO-000"},
            }
        }
        (raw_dir / f"page_{page_num:03d}.json").write_text(
            json.dumps(page_data, ensure_ascii=False), encoding="utf-8"
        )
    return raw_dir
