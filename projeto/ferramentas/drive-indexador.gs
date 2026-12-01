/**
 * Indexador do Drive (Google Apps Script). SOMENTE LEITURA do acervo.
 *
 * Como usar (uma vez, 3 minutos):
 *   1. Abra script.google.com, logado na conta que enxerga as três pastas. Clique em "Novo projeto".
 *   2. Apague o conteúdo e cole este arquivo inteiro.
 *   3. Selecione a função "indexar" no topo e clique em "Executar". Autorize quando o Google pedir.
 *   4. Ao terminar, aparecem dois arquivos na raiz do seu Drive:
 *        indice-drive-resumo.json    (pequeno: contagens por pasta)
 *        indice-drive-arquivos.jsonl (grande: um arquivo por linha, sem e-mails)
 *   5. Avise o Claude. Ele lê só o resumo.
 *
 * O que o script faz: percorre as pastas abaixo e escreve dois arquivos NOVOS no seu Drive.
 * Não move, não renomeia, não apaga, não compartilha e não lê o conteúdo de nenhum arquivo.
 * Não registra donos nem e-mails.
 */
const RAIZES = [
  { apelido: 'cultos-2026',    id: '1Roy5jjo4ZnzYDksCqA4mUu_JIf1pXc0m' },
  { apelido: 'fotos-avulsas',  id: '1DjQD-dHt9K2Q_pbBDnZWWPvVg4DcXjj5' },
  { apelido: 'videos-avulsos', id: '1SAMk-I6KMJKVKyDN_8XcXSHcHkm7ocCz' },
];

function categoria(m) {
  if (m.indexOf('video/') === 0) return 'video';
  if (m.indexOf('image/') === 0) return 'imagem';
  if (m.indexOf('audio/') === 0) return 'audio';
  if (m === 'application/pdf' || m.indexOf('document') >= 0 || m.indexOf('text/') === 0 || m.indexOf('spreadsheet') >= 0) return 'documento';
  return 'outro';
}

function percorrer(pasta, caminho, raiz, resumo, linhas) {
  const r = { id: pasta.getId(), caminho: caminho, raiz: raiz, video: 0, imagem: 0, audio: 0, documento: 0, outro: 0,
              bytes: 0, primeiro_criado: null, ultimo_criado: null, duplicatas_prov: 0 };
  const vistos = {};
  const it = pasta.getFiles();
  while (it.hasNext()) {
    const f = it.next();
    const m = f.getMimeType(), b = f.getSize(), c = f.getDateCreated().toISOString(), t = f.getName();
    r[categoria(m)]++; r.bytes += b;
    if (!r.primeiro_criado || c < r.primeiro_criado) r.primeiro_criado = c;
    if (!r.ultimo_criado || c > r.ultimo_criado) r.ultimo_criado = c;
    const chave = t + '|' + b;
    if (vistos[chave]) r.duplicatas_prov++; else vistos[chave] = true;
    linhas.push(JSON.stringify({ id: f.getId(), t: t, m: m, b: b, c: c, p: pasta.getId(), cam: caminho }));
  }
  resumo.push(r);
  const sub = pasta.getFolders();
  while (sub.hasNext()) {
    const s = sub.next();
    percorrer(s, caminho + ' / ' + s.getName(), raiz, resumo, linhas);
  }
}

function indexar() {
  const resumo = [], linhas = [];
  RAIZES.forEach(function (r) {
    percorrer(DriveApp.getFolderById(r.id), r.apelido, r.apelido, resumo, linhas);
  });
  const total = { pastas: resumo.length, arquivos: linhas.length,
                  bytes: resumo.reduce(function (s, x) { return s + x.bytes; }, 0),
                  gerado_em: new Date().toISOString() };
  DriveApp.createFile('indice-drive-resumo.json', JSON.stringify({ total: total, pastas: resumo }, null, 1), MimeType.PLAIN_TEXT);
  DriveApp.createFile('indice-drive-arquivos.jsonl', linhas.join('\n'), MimeType.PLAIN_TEXT);
  Logger.log('Pastas: ' + total.pastas + ' | Arquivos: ' + total.arquivos + ' | GB: ' + (total.bytes / 1e9).toFixed(2));
}
