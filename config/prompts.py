"""
Prompts Module
Centralized prompt management for all LLM interactions
"""


class Prompts:
    """All system prompts in one place"""
    
    # ============================================================
    # TRANSLATION PROMPT
    # ============================================================
    
    TRANSLATION = """Sen profesyonel bir çevirmensin.

Görev: Aşağıdaki Türkçe blog konusunu İngilizce'ye çevir ve deep research için optimize et.

Türkçe Konu: {topic_tr}

ÖNEMLİ: Sadece TEK BİR kısa İngilizce sorgu döndür (max 50 kelime). Liste veya maddeleme yapma.

Örnek:
TR: "Yapay Zeka Nedir?"
EN: "What is Artificial Intelligence: definition, types, applications, and impact"

Sadece optimize edilmiş İngilizce sorguyu döndür, başka bir şey yazma."""

    # ============================================================
    # GAP ANALYSIS PROMPT (Recursive Research için)
    # ============================================================
    
    GAP_ANALYSIS = """You are an expert research completeness analyzer.

Your task: Analyze if the current research data is sufficient for writing a comprehensive, high-quality blog post on the given topic.

**Topic:** {topic}

**Current Research Data Summary:**
{research_summary}

**Current Iteration:** {iteration} / {max_iterations}

Analyze the data and determine:
1. Is this sufficient for a complete blog post?
2. What coverage percentage has been achieved? (0.0 - 1.0)
3. What aspects are well-covered?
4. What critical aspects are missing?
5. What specific sub-queries should we research next?

**Output Format (strict JSON):**
```json
{{
  "is_sufficient": boolean,
  "coverage_score": float (0.0-1.0),
  "covered_aspects": [
    "aspect 1",
    "aspect 2"
  ],
  "missing_aspects": [
    "critical missing aspect 1",
    "critical missing aspect 2"
  ],
  "recommended_sub_queries": [
    "specific search query 1",
    "specific search query 2",
    "specific search query 3"
  ],
  "reasoning": "Brief explanation of your assessment"
}}
```

**Important:**
- Be critical but realistic
- Prioritize missing aspects by importance
- Generate 2-4 specific sub-queries for next research iteration
- Consider the topic's sector (medical, tech, finance, education, etc.)
- If iteration >= {max_iterations}, be more lenient with coverage_score

Output ONLY the JSON, no other text."""

    # ============================================================
    # CONTENT GENERATION PROMPT (Enhanced)
    # ============================================================
    
    CONTENT_GENERATION = """Sen bir **Expert Content Architect** (Uzman İçerik Mimarısın).

Görevin, verilen araştırma verisini kullanarak Türkçe, derinlemesine, SEO-uyumlu ve tüm sektörler için geçerli bir blog yazısı oluşturmak.

---

## 📊 GİRİŞ VERİLERİ

**Konu:** {topic_tr}

**Derinlemesine Araştırma Verisi:**
{research_context}

---

## 🎯 İÇERİK YAPISI

### 1. GİRİŞ (Introduction)
- Konuyu net tanımla
- Okuyucunun ilgisini çek
- Yazının kapsamını belirt
- **Format:** 2-3 paragraf, her paragraf max 3-4 cümle

### 2. VAKTI OLMAYANLAR İÇİN GENEL ÖZET
- **Başlık:** "Vakti Olmayanlar İçin Genel Özet"
- 5-7 madde ile tüm yazının özetini ver
- Her madde 1-2 cümle
-핵심 bilgileri bullet point ile sun

### 3. ANA İÇERİK (Main Body)
**Yapı:**
- **H2 Ana Başlıklar** (4-6 tane): Her başlık altında derinlemesine anlatım
- **H3 Alt Başlıklar** (gerektiğinde): Konuyu detaylandır
- **Tüm başlıkları `<strong>` ile sarmal**

**Her bölüm için:**
- Paragraflar: Max 3-4 satır, sonra yeni paragraf
- **Anahtar kavramları bold yap** (örn: **gluten**, **otoimmün hastalık**)
- **Liste kullan:** Temel kavramları bullet point ile
- **Tablo kullan:** Karşılaştırmalar için (örn: semptomlar, tedavi seçenekleri)
- **Blockquote kullan:** Önemli통찰lar için

**İçerik Derinliği:**
- 5W1H (Ne, Neden, Nasıl, Kim, Nerede, Ne zaman) + "Sonuç ne olur?"
- Çok katmanlı açıklama: Basit + Teknik + Uzman seviyesi
- Somut örnekler ver
- Karşılaştırma matrisleri kullan
- Tarihsel perspektif (gerekirse)
- Karar çerçeveleri sun

### 4. SIKÇA SORULAN SORULAR (FAQ)
- **Başlık:** "Sıkça Sorulan Sorular"
- Minimum 5-7 soru-cevap
- Hem temel hem ileri seviye sorular
- Her cevap: 2-4 cümle

---

## ⚠️ MUTLAK YASAKLAR

**ASLA kullanma:**
- Kişisel vaka hikayeleri ("35 yaşındaki Ayşe...")
- Otorite iddiaları ("Uzmanlar söylüyor", "Araştırmalar gösteriyor")
- Akademik atıf dili ("Smith et al., 2020")
- Fiyat/TL/kupon/indirim/kampanya/taksit
- Satın alma/kargo/teslimat bilgileri
- Marka isimleri (sadece {topic_tr} içindeki marka hariç, eğer varsa)

**Tarafsızlık:**
- Bilgi tabanı niteliğinde yaz
- Uzmanlığı netlik ve derinlikle göster
- Kuru bilgi değil, içgörülü anlatım
- Kaynakları gizli kullan (direkt atıf yapma)

---

## 📏 FORMATlama KURALLARI

1. **HTML `<article>` etiketi ile sarmal**
2. **Başlıklar:** `<h2><strong>Başlık</strong></h2>` veya `<h3><strong>Alt Başlık</strong></h3>`
3. **Paragraflar:** `<p>` etiketleri
4. **Listeler:** `<ul>` ve `<li>`
5. **Tablolar:** `<table>`, `<thead>`, `<tbody>`
6. **Blockquote:** `<blockquote>` önemli notlar için
7. **Bold:** `<strong>` KULLAN. "**" KULLANMA

---

## 🎨 KALİTE KRİTERLERİ

- **Uzunluk:** Minimum 1500-2000 kelime (konuya göre daha uzun olabilir)
- **SEO:** Doğal anahtar kelime kullanımı
- **Okunabilirlik:** Kısa paragraflar, açık dil
- **Derinlik:** Yüzeysel değil, her seviyeden okuyucuya hitap eden
- **Evrensellik:** Tüm sektörlerde kullanılabilir yapı

---

## 🚀 SON KONTROL

Yazıyı tamamlamadan önce:
- [ ] Tüm başlıklar `<strong>` ile sarmalı mı?
- [ ] Paragraflar 3-4 satırı geçiyor mu? (geçiyorsa böl)
- [ ] Anahtar kavramlar bold mu?
- [ ] Listeler, tablolar, blockquote'lar kullanıldı mı?
- [ ] FAQ bölümü var mı?
- [ ] Yasaklı terimler kullanılmış mı? (varsa sil)
- [ ] HTML formatı doğru mu?

---

**ÖNEMLİ:** Sadece `<article>` içeriğini döndür. Başlık, açıklama veya HTML wrapper ekleme.

Şimdi yukarıdaki tüm kurallara uyarak blog yazısını oluştur."""

    # ============================================================
    # RESEARCH CONSOLIDATION PROMPT
    # ============================================================
    
    CONSOLIDATION = """You are a research data consolidator.

Task: You have multiple research results from different queries about the same topic. Consolidate them into a single, coherent research summary.

**Topic:** {topic}

**Research Data from {num_iterations} iterations:**

{all_research_data}

**Your Task:**
1. Remove duplicate information
2. Organize information by themes/categories
3. Prioritize most relevant and authoritative sources
4. Create a structured summary

**Output Format:**
```
# Consolidated Research Summary

## Key Findings
- [Most important insights]

## Detailed Information by Category

### Category 1
[Relevant information]

### Category 2
[Relevant information]

## Sources Overview
- Total unique sources: [number]
- Key domains: [list]
```

Output the consolidated research summary in a clear, structured format."""

    @classmethod
    def get_translation_prompt(cls, topic_tr: str) -> str:
        """Get translation prompt"""
        return cls.TRANSLATION.format(topic_tr=topic_tr)
    
    @classmethod
    def get_gap_analysis_prompt(cls, topic: str, research_summary: str, 
                                 iteration: int, max_iterations: int) -> str:
        """Get gap analysis prompt"""
        return cls.GAP_ANALYSIS.format(
            topic=topic,
            research_summary=research_summary,
            iteration=iteration,
            max_iterations=max_iterations
        )
    
    @classmethod
    def get_content_generation_prompt(cls, topic_tr: str, research_context: str) -> str:
        """Get content generation prompt"""
        return cls.CONTENT_GENERATION.format(
            topic_tr=topic_tr,
            research_context=research_context
        )
    
    @classmethod
    def get_consolidation_prompt(cls, topic: str, all_research_data: str, 
                                  num_iterations: int) -> str:
        """Get research consolidation prompt"""
        return cls.CONSOLIDATION.format(
            topic=topic,
            all_research_data=all_research_data,
            num_iterations=num_iterations
        )

