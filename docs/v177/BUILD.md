# Reproduzir e desenvolver a V177

A pasta `dist/` versionada neste repositório público é **parcial**. Ela não deve ser servida diretamente para reproduzir a V177. O `index.html` aponta para módulos e cargas iniciais cujo conteúdo integra o artefato privado; a instalação de dependências não os recupera.

O build configura uma reprodução local exata, sem buscar dados no site em produção e sem redistribuir as bases acadêmicas. O repositório acadêmico privado mantém o manifesto integral e a indicação do pacote arquivado.

## Pré-requisitos e comandos

Node.js 18+ e Python 3.9+ (biblioteca padrão; não há dependências npm). Use Linux, macOS ou WSL, porque o acervo histórico existente inclui nomes de arquivo com `:`, incompatíveis com caminhos Windows nativos. Use o ZIP integral autorizado pelo proprietário, `Halftime-V177-dist.zip`, sem descompactá-lo manualmente.

```bash
# O build encontra o ZIP na raiz, em .halftime-cache/,
# em ../tcc/reproducao/halftime-v177/ ou em ~/Downloads/.
npm run build
npm run build:verify
npm run test:runtime
npm run dev
```

Se o arquivo foi anexado em outro diretório (por exemplo, no ambiente de um agente):

```bash
export HALFTIME_RELEASE_ZIP=/caminho/Halftime-V177-dist.zip
npm run build
npm run dev
```

Ou `npm run build -- --archive /caminho/Halftime-V177-dist.zip`.
O servidor local abre em http://127.0.0.1:8080. A saída fica em `.halftime-build/v177/dist`; o build não sobrescreve fontes do Git. Uma saída anterior é preservada em diretório de backup na reconstrução.

## Garantias e modo de desenvolvimento

- 3.410 arquivos, 255.658.550 bytes descompactados; ZIP de 60.863.095 bytes.
- SHA-256 ZIP: `a9998dfa6354277cea16b288ce293f3344f08a6a9b19f3f8d1d44b6a8d9736dd`.
- SHA-256 do manifesto interno: `9a855251aaa6a305a4e739427a6d2e352e59ccdde0feded438d81973407420a8`.
- Origem: commit da publicação `c0ef023db817091c74e5993721f5039df940dfc4`.
- São verificados o ZIP, manifesto, conjunto exato de arquivos, tamanhos e hash de cada arquivo. Não há download silencioso, dados fictícios, credenciais ou fallback para dados de outra temporada. Sem o artefato, o build falha com uma instrução explícita.

`npm run build:dev` e `npm run dev:overlay` aplicam ao artefato alterações de código/assets públicos do worktree posteriores ao commit público `03866c6afea6b3e01fd8de9d300f8e80ef0b4aab`, inclusive arquivos novos não ignorados. É necessário manter esse commit no histórico local (não usar clone raso sem buscá-lo). Esse modo não representa mais a cópia exata da V177: `build:verify` e `test:runtime` são para o build exato. Alterações nos módulos privados devem ser desenvolvidas e versionadas no acervo autorizado; não versionar o cache ou os dados neste Git público. O build reproduz o produto publicado, **não** refaz coleta, calibração ou treino do modelo a partir de fontes primárias.

`npm run test:build` verifica o empacotamento e rejeita entradas incompletas, extravio, adulteração ou travessia de diretório em fixtures sem dados privados. `npm run test:runtime` verifica HTTP e SHA-256 dos arquivos de entrada e dependências conhecidas, inclusive shell, motores e pacotes gzip. Não substitui o teste de interação visual.
