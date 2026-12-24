const $ = id => document.getElementById(id);
$('study').addEventListener('click', () => {
  const active = document.body.classList.toggle('study');
  $('study').setAttribute('aria-pressed', String(active));
  $('study').textContent = active ? '显示全部解析' : '自测模式';
  document.querySelectorAll('.solution').forEach(el => el.open = !active);
});
let printState;
window.addEventListener('beforeprint', () => {
  printState = [...document.querySelectorAll('details')].map(el => [el, el.open]);
  printState.forEach(([el]) => el.open = true);
});
window.addEventListener('afterprint', () => printState?.forEach(([el, open]) => el.open = open));
$('print').addEventListener('click', () => window.print());
// Enhance the static study notes. Without scripts, every solution remains readable.
const questions = [...document.querySelectorAll('.question')];
function focusQuestion(q) {
  q.scrollIntoView({block:'start',behavior:'instant'});
  q.querySelector('.choice').focus({preventScroll:true});
}
questions.forEach((q,index) => {
  const {key,mode} = q.dataset;
  const multiple = mode.startsWith('multi');
  const review = mode.endsWith('review');
  const solution = q.querySelector('.solution');
  const list = q.querySelector('.options');
  if ([...list.children].some(item => item.textContent.length > 24)) list.classList.add('long');
  const actions = document.createElement('div');
  actions.className = 'quiz-actions';
  actions.innerHTML = '<span role="status"></span><button type="button" class="primary">提交答案</button><button type="button" hidden>重做</button>';
  list.after(actions);
  const status = actions.firstElementChild;
  const [submit,resetButton] = actions.querySelectorAll('button');
  const next = document.createElement('button');
  next.type = 'button';
  next.textContent = '下一题 →';
  next.onclick = () => focusQuestion(questions[index+1]);
  if (questions[index+1]) actions.append(next);
  const buttons = [...list.children].map((li,i) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'choice';
    b.value = String.fromCharCode(65+i);
    const label = document.createElement('span');
    label.append(...li.childNodes);
    b.append(label,document.createElement('small'));
    li.append(b);
    b.onclick = () => {
      if (q.dataset.verdict) reset();
      b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') !== 'true');
      if (!multiple) grade();
      else selectionStatus();
    };
    return b;
  });
  const selected = () => buttons.filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.value).join('');
  function selectionStatus() {
    const answer = selected();
    submit.disabled = !answer;
    status.textContent = multiple ? (answer ? '已选 '+answer : '多选题 · 可选多项') : '';
    actions.hidden = !multiple;
  }
  function reset() {
    delete q.dataset.verdict;
    for (const b of buttons) {
      b.setAttribute('aria-pressed','false');
      b.lastElementChild.textContent = '';
      delete b.dataset.mark;
    }
    resetButton.hidden = next.hidden = true;
    submit.hidden = !multiple;
    if (document.body.classList.contains('study')) solution.open = false;
    selectionStatus();
  }
  function grade() {
    const answer = selected();
    if (!answer) return;
    const correct = multiple ? answer===key : key.includes(answer);
    const verdict = review ? 'review' : correct ? 'right' : 'wrong';
    const title = review ? '有争议 · 查看解析' : correct ? '✓ 回答正确' : '✕ 回答错误';
    q.dataset.verdict = verdict;
    for (const b of buttons) {
      const picked = answer.includes(b.value);
      const valid = key.includes(b.value);
      if (review) b.lastElementChild.textContent = picked ? '已选' : '';
      else if (valid) {
        b.dataset.mark = 'right';
        b.lastElementChild.textContent = picked ? '✓ 正确' : multiple ? '漏选' : '可选';
      } else if (picked) {
        b.dataset.mark = 'wrong';
        b.lastElementChild.textContent = '✕ 错选';
      }
    }
    actions.hidden = resetButton.hidden = false;
    submit.hidden = true;
    status.textContent = title + ' · 你选了 ' + answer;
    next.hidden = false;
    solution.open = true;
    const answerBlock = solution.querySelector('.answer');
    if (answerBlock.getBoundingClientRect().bottom > window.innerHeight) {
      actions.scrollIntoView({block:'center'});
    }
  }
  submit.onclick = grade;
  resetButton.onclick = () => {reset(); focusQuestion(q);};
  reset();
});


const sections = [...document.querySelectorAll('main section')];
let activeLink;
function trackSection() {
  const section = sections.find(s=>s.getBoundingClientRect().bottom>110);
  const link = section && document.querySelector('nav a[href="#'+section.id+'"]');
  if (link === activeLink) return;
  activeLink?.classList.remove('current');
  activeLink = link;
  link?.classList.add('current');
}
window.addEventListener('scroll',trackSection,{passive:true});
trackSection();
