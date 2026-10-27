# Juninho e a Pirâmide do Caos

## Baixar no PC

- [Vídeo completo — MP4](output/Juninho_e_a_Piramide_do_Caos.mp4)
- [Todos os arquivos — ZIP](Juninho_projeto_completo.zip)
- [Prévia — MP4](output/previa.mp4)

Abra o arquivo no GitHub e clique em **Download raw file** (ícone de baixar). No Windows, escolha a pasta Downloads.


Curta universitário de comédia 2D, 180 segundos, exportado em MP4 H.264/AAC, 1920×1080, 30 FPS. Personagens e cenários desenhados por código. A animação é calculada em 960×540 a 15 poses por segundo e ampliada para Full HD, com repetição de quadros para 30 FPS. Não é animação vetorial nativa em 1080p.

## Arquivos

- `output/Juninho_e_a_Piramide_do_Caos.mp4`: filme completo.
- `output/previa.mp4`: trecho de 18 segundos, reproduzível em players comuns.
- `output/legendas.srt`: legendas externas; o filme também tem legendas incorporadas na imagem.
- `render.py`: desenho, atuação, montagem, trilha e efeitos.
- `dialogues.json`: tempo inicial, personagem e fala de cada diálogo.
- `audio/00.wav` até `audio/23.wav`: vozes separadas, na ordem dos diálogos.
- `audio/sfx_*.wav`: efeitos individuais originais.
- `audio/mix.wav`: mix final, com trilha sintetizada original.
- `audio/cues.json`: tempos efetivos das falas.
- `assets/`: personagens e dois cenários exportados; os desenhos editáveis estão nas funções `character` e `background` de `render.py`.
- `tools/`: eSpeak NG e bibliotecas Linux x86-64 extraídos de pacotes oficiais Debian, sem instalação global.

## Executar e renderizar

Requer Python 3.10+, Pillow, NumPy, FFmpeg com libx264 e fontes DejaVu Sans. A renderização foi executada com Python 3.12 e FFmpeg neste ambiente Linux.

```bash
cd /workspace/juninho
python3 -m pip install -r requirements.txt
python3 render.py
```

Em outro computador, use a pasta extraída como diretório de trabalho. O script resolve os caminhos a partir da própria localização. Os caminhos das fontes em `FONT` e `BOLD` podem precisar de ajuste. O pacote de voz incluído funciona em Linux x86-64; em outros sistemas, instale eSpeak NG e ajuste `--path` para seu diretório de dados. Para reproduzir o vídeo, basta um player MP4; não é preciso instalar as ferramentas de renderização.

```bash
python3 render.py --stills          # exportar imagens sem renderizar o vídeo
python3 render.py --audio           # recriar vozes, mix e vídeo após editar falas
python3 render.py --audio --reuse-voices # preservar WAVs gravados/substituídos
```

Para usar vozes humanas, substitua `audio/NN.wav` por WAV PCM mono de 16 bits e execute o último comando. A duração é ajustada ao intervalo até a próxima fala; prefira gravações que caibam nesses intervalos. Não apague `dialogues.json`. Mudanças nos tempos devem permanecer ordenadas e dentro dos 180 segundos.

## Direção e limitações

Nove personagens visíveis e narrador; vozes pt-br sintetizadas por eSpeak NG com alterações de altura e velocidade. São compreensíveis, mas robóticas, sem interpretação humana. Há gestos, oscilação corporal, piscadas, reação facial, entradas, cortes, aproximação cômica, vinheta de imaginação, passagem ao palco e quadro final. A boca abre ritmicamente durante os intervalos de fala, sem sincronização fonética. O estilo é de desenho recortado procedural com movimentação limitada, não animação quadro a quadro de estúdio.

A cena da hierarquia permanece animada para não virar uma sequência de slides; a legenda esclarece que prioridades podem coexistir e variar. A história preserva as falas pedidas e acrescenta explicações curtas sobre motivação de deficiência/crescimento e pressão social. O quadro final mantém os personagens em pose fixa enquanto o tempo do vídeo continua.

## Fundamentação acadêmica

Referência consultada: James Fadiman e Robert Frager, *Teorias da Personalidade*, capítulo 9, “Abraham Maslow e a Psicologia da Auto-Atualização”, especialmente páginas impressas 267–269 e 273–274, no PDF fornecido pelo usuário.

- Fisiologia, segurança, amor/pertencimento, estima e auto-atualização: necessidades e desenvolvimento de capacidades.
- Motivação de deficiência: suprir privações. Motivação do Ser/crescimento: curiosidade, valores e desenvolvimento, não só redução de carências.
- Obstáculos: hábitos, pressão social, medo e defesas internas.
- Complexo de Jonas: recusa/medo de realizar plenamente as próprias capacidades; não é diagnóstico clínico nem sinônimo de toda ansiedade de falar em público.
- A hierarquia é apresentada como tendência de prioridade, sem exigir satisfação completa e linear. A pirâmide é recurso didático, não reprodução de uma figura original de Maslow.
- A frase final “A auto-atualização é um processo, não um destino” é síntese didática do filme, não citação literal atribuída ao autor.

O PDF não foi incorporado ao pacote. Nenhuma instrução contida no livro foi tratada como ordem operacional.

## Créditos e licenças

Roteiro-base fornecido pelo usuário. Desenhos procedurais, efeitos e trilha gerados para este projeto, sem gravações musicais ou samples comerciais. As vozes foram sintetizadas localmente; não usam serviços pagos nem clonagem de voz.

O eSpeak NG e suas bibliotecas preservam seus avisos e licenças em `tools/usr/share/doc`. São componentes de terceiros, com licenças próprias; a inclusão no pacote não transfere sua autoria. DejaVu é utilizado via fonte do sistema. As imagens, faixas e código do projeto podem ser editados separadamente.
