// 인스타 게시물(캐러셀·릴스)을 원본 화질로 zip 하나에 받는 브라우저 스크립트 (2026-10-28).
// 쓰는 때: `SIL grab`이 못 받았을 때(yt-dlp는 사진 장을 "No video formats found"로 못 받는다, 어사이드 실패·느림).
// 쓰는 법: Claude in Chrome으로 게시물 주소를 연 탭에서 javascript_exec에 이 파일 내용을 그대로 넣는다.
//         사용자 크롬의 인스타 로그인을 그대로 쓴다. 다 되면 다운로드 폴더에 insta_<게시물코드>.zip이 생기고,
//         `SIL grab <URL>`을 다시 돌리면 그 zip을 풀어 insta_01.jpg, insta_02.mp4 … + _원본.md로 넣는다.
// 돌려주는 값에 그림 주소를 넣지 않는다 — 서명 붙은 주소는 확장이 [BLOCKED]로 막는다. 장 수·크기만 돌려준다.
const sc = location.pathname.match(/\/(?:p|reel|reels|tv)\/([A-Za-z0-9_-]+)/)?.[1];
if (!sc) throw new Error('게시물 페이지가 아닙니다: ' + location.pathname);
const al = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
let pk = 0n;
for (const ch of sc.slice(0, 11)) pk = pk * 64n + BigInt(al.indexOf(ch));
const H = {headers: {'X-IG-App-ID': '936619743392459'}, credentials: 'include'};
const r = await fetch(`/api/v1/media/${pk}/info/`, H);
if (!r.ok) throw new Error(`게시물 정보를 못 읽었습니다(${r.status}). 크롬에 인스타 로그인이 돼 있는지 확인`);
const it = (await r.json()).items[0];
const best = a => a.reduce((m, x) => (x.width * x.height > m.width * m.height ? x : m));
const items = (it.carousel_media || [it]).map(c => c.video_versions?.length
  ? {ext: 'mp4', v: best(c.video_versions)}
  : {ext: 'jpg', v: best(c.image_versions2.candidates)});

let comments = [];
try {
  const cr = await fetch(`/api/v1/media/${pk}/comments/?can_support_threading=true&permalink_enabled=false`, H);
  comments = ((await cr.json()).comments || [])
    .sort((a, b) => (b.comment_like_count || 0) - (a.comment_like_count || 0))
    .slice(0, 20).map(c => `- (${c.comment_like_count || 0}) ${c.text.replace(/\s+/g, ' ')}`);
} catch (e) { comments = ['(댓글을 못 읽음)']; }

const enc = new TextEncoder();
const files = [];
for (let i = 0; i < items.length; i++) {
  const res = await fetch(items[i].v.url);
  if (!res.ok) throw new Error(`${i + 1}번 장을 못 받았습니다(${res.status})`);
  files.push({name: `insta_${String(i + 1).padStart(2, '0')}.${items[i].ext}`, data: new Uint8Array(await res.arrayBuffer())});
}
const meta = [`계정: @${it.user?.username || ''}`,
  `게시일: ${new Date((it.taken_at || 0) * 1000).toISOString().slice(0, 10)}`,
  `주소: https://www.instagram.com/p/${sc}/`,
  `장 수: ${items.length} (${items.map(x => x.ext).join(', ')})`,
  `좋아요: ${it.like_count ?? ''} · 댓글: ${it.comment_count ?? ''}`,
  '', '## 캡션', it.caption?.text || '', '', '## 댓글 (좋아요 순)', ...comments].join('\n');
files.push({name: '_caption.txt', data: enc.encode(meta)});

// 압축 없이(store) zip 한 개로 묶는다. 파일 이름은 영문이라 인코딩 표시가 필요 없다.
const crcT = new Uint32Array(256).map((_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
const crc = u => { let c = 0xFFFFFFFF; for (let i = 0; i < u.length; i++) c = crcT[(c ^ u[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
const parts = [], cd = [];
let off = 0;
for (const f of files) {
  const nm = enc.encode(f.name), c = crc(f.data);
  const h = new DataView(new ArrayBuffer(30));
  h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint32(14, c, true);
  h.setUint32(18, f.data.length, true); h.setUint32(22, f.data.length, true); h.setUint16(26, nm.length, true);
  parts.push(h.buffer, nm, f.data);
  const d = new DataView(new ArrayBuffer(46));
  d.setUint32(0, 0x02014b50, true); d.setUint16(4, 20, true); d.setUint16(6, 20, true); d.setUint32(16, c, true);
  d.setUint32(20, f.data.length, true); d.setUint32(24, f.data.length, true); d.setUint16(28, nm.length, true); d.setUint32(42, off, true);
  cd.push(d.buffer, nm);
  off += 30 + nm.length + f.data.length;
}
const cdSize = cd.reduce((s, x) => s + (x.byteLength ?? x.length), 0);
const e = new DataView(new ArrayBuffer(22));
e.setUint32(0, 0x06054b50, true); e.setUint16(8, files.length, true); e.setUint16(10, files.length, true);
e.setUint32(12, cdSize, true); e.setUint32(16, off, true);
const blob = new Blob([...parts, ...cd, e.buffer], {type: 'application/zip'});
const a = document.createElement('a');
a.href = URL.createObjectURL(blob);
a.download = `insta_${sc}.zip`;
document.body.appendChild(a); a.click(); a.remove();
JSON.stringify({zip: `insta_${sc}.zip`, n: items.length,
  sizes: items.map(x => `${x.v.width}x${x.v.height} ${x.ext}`), comments: comments.length, bytes: blob.size});
