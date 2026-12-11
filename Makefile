# Gera os PDFs em pdf/ a partir dos arquivos Markdown.
#   make          -> todos os PDFs
#   make short | sumula | full
#   make clean    -> apaga os PDFs gerados

BUILD := _build/build.sh
DEPS  := $(BUILD) _build/cv.latex _build/style.tex _build/common.tex _build/filters.lua data/numbers.yaml
LANGS := PT EN

SHORT  := $(foreach l,$(LANGS),pdf/ALCunha_CV-Short_$(l).pdf)
SUMULA := $(foreach l,$(LANGS),pdf/ALCunha_Sumula-FAPESP_$(l).pdf)
FULL   := $(foreach l,$(LANGS),pdf/ALCunha_CV-Full_$(l).pdf)

.PHONY: all short sumula full clean lattes numbers profile
all: short sumula full
short:  $(SHORT)
sumula: $(SUMULA)
full:   $(FULL)

pdf/ALCunha_CV-Short_%.pdf: cv-short/cv-short_%.md $(DEPS)
	@$(BUILD) $< $@
pdf/ALCunha_Sumula-FAPESP_%.pdf: fapesp-sumula/sumula_%.md $(DEPS)
	@$(BUILD) $< $@
pdf/ALCunha_CV-Full_%.pdf: cv-full/cv-full_%.md $(DEPS)
	@$(BUILD) $< $@

# Atualização a partir do Lattes (o XML fica só no computador; não vai para o git)
#   make lattes   -> relatório do que está no Lattes e falta no CV completo
#   make numbers  -> recalcula data/numbers.yaml e regera o CV completo em inglês
lattes:
	python3 _build/lattes_sync.py

numbers:
	python3 _build/full_en.py
	python3 _build/numbers.py

data/numbers.yaml: cv-full/cv-full_PT.md data/manual.yaml _build/numbers.py
	python3 _build/numbers.py

# README do perfil do GitHub (repositório albnc/albnc, clonado ao lado deste)
PROFILE ?= ../albnc/README.md
profile: data/numbers.yaml
	python3 _build/profile_readme.py $(PROFILE)

clean:
	rm -f pdf/*.pdf
