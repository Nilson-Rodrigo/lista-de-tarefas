import { useEffect, useRef, useState } from "react";
import {
  ArrowUpRight, CalendarDays, Check, CheckCircle2, Circle, ClipboardList, Clock3,
  ListTodo, Plus, Search, Pencil, Trash2, X, Loader2, AlertCircle, RefreshCw, Menu, Orbit, Sparkles, ArrowRight, Rocket, WifiOff, HelpCircle
} from "lucide-react";
import { api, API_URL, DATA_MODE } from "./services/api";
import SpaceSound from "./components/SpaceSound";
import InstallApp from "./components/InstallApp";

const filtros = [
  { id: "todas", nome: "Todas as tarefas", icon: ListTodo },
  { id: "pendentes", nome: "Pendentes", icon: Clock3 },
  { id: "concluidas", nome: "Concluídas", icon: CheckCircle2 },
];
const dataHoje = new Intl.DateTimeFormat("pt-BR", { weekday: "long", day: "numeric", month: "long" }).format(new Date());
const formatarData = (valor) => {
  const data = new Date(valor);
  return Number.isNaN(data.getTime()) ? "" : new Intl.DateTimeFormat("pt-BR", { day: "2-digit", month: "short" }).format(data);
};

function TaskModal({ tarefa, fechar, salvar, saving, erro }) {
  const [titulo, setTitulo] = useState(tarefa?.titulo ?? "");
  const [descricao, setDescricao] = useState(tarefa?.descricao ?? "");
  const [concluida, setConcluida] = useState(tarefa?.concluida ?? false);
  const dialog = useRef(null);
  useEffect(() => {
    dialog.current?.showModal();
  }, []);
  function submit(event) {
    event.preventDefault();
    if (titulo.trim()) salvar({ titulo: titulo.trim(), descricao: descricao.trim() || null, concluida });
  }
  return <dialog ref={dialog} className="modal" onCancel={e => { e.preventDefault(); if (!saving) fechar(); }}>
    <form onSubmit={submit}>
      <div className="modal-heading"><div><h2>{tarefa ? "Editar tarefa" : "Nova tarefa"}</h2><p>{tarefa ? "Atualize os detalhes da sua tarefa." : "O que você precisa fazer?"}</p></div><button type="button" className="icon-button" onClick={fechar} disabled={saving} aria-label="Fechar"><X size={21}/></button></div>
      <label htmlFor="titulo">Título</label>
      <input id="titulo" autoFocus required maxLength={120} value={titulo} onChange={e => setTitulo(e.target.value)} placeholder="Ex.: Estudar para a avaliação" />
      <label htmlFor="descricao">Descrição <span className="optional">opcional</span></label>
      <textarea id="descricao" rows={4} maxLength={1000} value={descricao} onChange={e => setDescricao(e.target.value)} placeholder="Adicione detalhes..." />
      {tarefa && <label className="check-label"><input type="checkbox" checked={concluida} onChange={e => setConcluida(e.target.checked)} /> Marcar como concluída</label>}
      {erro && <p className="error" role="alert"><AlertCircle size={16}/>{erro}</p>}
      <div className="modal-actions"><button type="button" className="secondary-button" disabled={saving} onClick={fechar}>Cancelar</button><button className="primary-button" type="submit" disabled={saving || !titulo.trim()}>{saving ? <Loader2 className="spin" size={18}/> : <Check size={18}/>} {saving ? "Salvando..." : tarefa ? "Salvar alterações" : "Criar tarefa"}</button></div>
    </form>
  </dialog>;
}

function ConfirmDelete({ tarefa, fechar, excluir, saving, erro }) {
  const dialog = useRef(null);
  useEffect(() => { dialog.current?.showModal(); }, []);
  return <dialog className="modal confirm" ref={dialog} onCancel={e => { e.preventDefault(); if (!saving) fechar(); }}>
    <div className="delete-symbol"><Trash2 size={25}/></div>
    <h2>Excluir tarefa?</h2>
    <p>A tarefa <strong>{tarefa.titulo}</strong> será removida permanentemente.</p>
    {erro && <p className="error" role="alert"><AlertCircle size={16}/>{erro}</p>}
    <div className="modal-actions"><button className="secondary-button" onClick={fechar} disabled={saving}>Cancelar</button><button className="danger-button" onClick={excluir} disabled={saving}>{saving ? "Excluindo..." : "Excluir tarefa"}</button></div>
  </dialog>;
}

export default function App() {
  const [tarefas, setTarefas] = useState([]);
  const [filtro, setFiltro] = useState("todas");
  const [busca, setBusca] = useState("");
  const [loading, setLoading] = useState(true);
  const [erro, setErro] = useState("");
  const [modal, setModal] = useState(null);
  const [exclusao, setExclusao] = useState(null);
  const [saving, setSaving] = useState(false);
  const [erroModal, setErroModal] = useState("");
  const [busyId, setBusyId] = useState(null);
  const [menu, setMenu] = useState(false);
  const [aviso, setAviso] = useState("");
  const [online, setOnline] = useState(navigator.onLine);
  const [help, setHelp] = useState(false);
  const helpRef = useRef(null);
  const base = import.meta.env.BASE_URL;
  const podeAlterar = DATA_MODE === "local" || online;
  useEffect(() => {
    const onOnline = () => { setOnline(true); carregar(); };
    const onOffline = () => setOnline(false);
    window.addEventListener("online", onOnline);
    window.addEventListener("offline", onOffline);
    return () => { window.removeEventListener("online", onOnline); window.removeEventListener("offline", onOffline); };
  }, []);
  useEffect(() => { if (help) helpRef.current?.showModal(); }, [help]);

  async function carregar() {
    setLoading(true); setErro("");
    try { setTarefas(await api.listar()); }
    catch (error) { setErro(error.message); }
    finally { setLoading(false); }
  }
  useEffect(() => { carregar(); }, []);
  useEffect(() => { if (!aviso) return; const timer = setTimeout(() => setAviso(""), 3200); return () => clearTimeout(timer); }, [aviso]);
  const total = tarefas.length;
  const feitas = tarefas.filter(t => t.concluida).length;
  const pendentes = total - feitas;
  const percentual = total ? Math.round(feitas / total * 100) : 0;
  const counts = { todas: total, pendentes, concluidas: feitas };
  const visiveis = tarefas.filter(t => {
    if (filtro === "pendentes" && t.concluida) return false;
    if (filtro === "concluidas" && !t.concluida) return false;
    const texto = (t.titulo + " " + (t.descricao || "")).toLocaleLowerCase("pt-BR");
    return texto.includes(busca.trim().toLocaleLowerCase("pt-BR"));
  }).sort((a,b) => Number(a.concluida) - Number(b.concluida) || b.id - a.id);

  function abrir(tarefa = null) { setHelp(false); setErroModal(""); setModal({ tarefa }); }
  function escolherFiltro(id) { setFiltro(id); setBusca(""); setMenu(false); setHelp(false); }
  function fechar() { if (!saving) { setModal(null); setExclusao(null); setErroModal(""); } }
  async function salvar(dados) {
    setSaving(true); setErroModal("");
    try {
      const edit = modal.tarefa;
      const resultado = edit ? await api.atualizar(edit.id, dados) : await api.criar(dados);
      setTarefas(old => edit ? old.map(t => t.id === resultado.id ? resultado : t) : [...old, resultado]);
      setModal(null); setAviso(edit ? "Tarefa atualizada." : "Tarefa criada.");
    } catch (error) { setErroModal(error.message); }
    finally { setSaving(false); }
  }
  async function alternar(tarefa) {
    setBusyId(tarefa.id); setErro("");
    try {
      const atualizada = await api.atualizar(tarefa.id, { titulo: tarefa.titulo, descricao: tarefa.descricao, concluida: !tarefa.concluida });
      setTarefas(old => old.map(t => t.id === tarefa.id ? atualizada : t));
      setAviso(atualizada.concluida ? "Tarefa concluída!" : "Tarefa reaberta.");
    } catch (error) { setErro(error.message); }
    finally { setBusyId(null); }
  }
  async function excluir() {
    setSaving(true); setErroModal("");
    try {
      await api.excluir(exclusao.id);
      setTarefas(old => old.filter(t => t.id !== exclusao.id));
      setExclusao(null); setAviso("Tarefa excluída.");
    } catch (error) { setErroModal(error.message); }
    finally { setSaving(false); }
  }
  return <div className="app-shell">
    <header className="mobile-top">
      <button className="icon-button" aria-label={menu ? "Fechar menu" : "Abrir menu"} onClick={() => setMenu(!menu)}><Menu size={23}/></button>
      <a href={base} className="brand"><span className="brand-icon"><Orbit size={24}/></span>feito<span>.</span></a>
      <InstallApp compact/>
    </header>
    {menu && <button className="mobile-overlay" aria-label="Fechar menu" onClick={() => setMenu(false)}/>}
    <aside className={"sidebar" + (menu ? " open" : "")}>
      <a href={base} className="brand"><span className="brand-icon"><Orbit size={29} strokeWidth={2.2}/></span><span className="brand-type"><strong>feito<span>.</span></strong><small>ESTAÇÃO DE TAREFAS</small></span></a>
      <button className="primary-button side-add" onClick={() => {abrir(); setMenu(false);}} disabled={!podeAlterar}><Plus size={20}/> Nova tarefa</button>
      <nav aria-label="Filtros das tarefas">
        <span className="nav-title">MISSÕES</span>
        {filtros.map(({ id, nome, icon: Icon }) => <button key={id} className={"nav-item" + (filtro === id ? " active" : "")} onClick={() => escolherFiltro(id)} aria-pressed={filtro === id}><Icon size={19}/><span>{nome}</span><span className="nav-count">{counts[id]}</span></button>)}
      </nav>
      <button className="jivas-side" onClick={() => { setMenu(false); setHelp(true); }}>
        <span className="jivas-avatar"/><span><strong>Jivas</strong><small>Seu copiloto</small></span><HelpCircle size={17}/>
      </button>
      <div className="side-bottom">
        <SpaceSound/>
        <InstallApp/>
        <div className="side-line"/>{DATA_MODE === "api" && <a href={API_URL + "/docs"} target="_blank" rel="noreferrer" className="api-link"><span>Documentação da API</span><ArrowUpRight size={16}/></a>}
      </div>
    </aside>
    <main>
      <header className="page-header"><div><div className="date"><CalendarDays size={17}/><span>{dataHoje}</span></div><h1>Minhas tarefas<span>.</span></h1><p>Seu espaço, seu ritmo, uma missão de cada vez.</p></div><button className="primary-button desktop-add" disabled={!podeAlterar} onClick={() => abrir()}><Plus size={20}/> Nova tarefa</button></header>
      {DATA_MODE === "local" ? <div className="offline-banner" role="status"><Sparkles size={18}/> Modo demonstração: seus dados ficam salvos neste navegador.</div> : !online && <div className="offline-banner" role="status"><WifiOff size={18}/> Sem conexão. Reconecte-se para consultar e alterar suas tarefas.</div>}
      <section className="jivas-hero" aria-label="Assistente Jivas">
        <div className="hero-content">
          <span className="hero-kicker"><Sparkles size={16}/> SEU COPILOTO DE MISSÕES</span>
          <h2>Olá, viajante.<br/><span>Eu sou o Jivas!</span></h2>
          <p>{loading ? "Preparando sua estação..." : erro ? "Conecte-se à API para consultar suas missões." : !total ? "Sua próxima missão começa com um pequeno passo. Crie uma tarefa e vamos juntos." : !pendentes ? "Missões concluídas! Aproveite o progresso e planeje seu próximo objetivo." : `Você tem ${pendentes} ${pendentes === 1 ? "missão pendente" : "missões pendentes"}. Que tal avançar uma de cada vez?`}</p>
          <div className="hero-actions"><button className="primary-button" disabled={!podeAlterar} onClick={() => total && pendentes ? escolherFiltro("pendentes") : abrir()}>{total && pendentes ? "Ver pendentes" : "Criar missão"}<ArrowRight size={16}/></button><button className="hero-help" onClick={() => setHelp(true)}>Como usar <HelpCircle size={15}/></button></div>
        </div>
      </section>
      <section className="overview" aria-label="Resumo de tarefas">
        <div className="progress-card"><div className="progress-info"><span className="progress-label">Seu progresso</span><strong>{percentual}%</strong><p>{total === 0 ? "Adicione sua primeira tarefa." : `${feitas} de ${total} tarefas concluídas`}</p></div><div className="ring" role="img" aria-label={percentual + "% concluído"} style={{ "--progress": `${percentual}%` }}><div><Check size={34} strokeWidth={2.8}/></div></div></div>
        <div className="stat-card"><div className="stat-icon total"><ClipboardList size={22}/></div><div><span>Total de tarefas</span><strong>{total}</strong></div></div>
        <div className="stat-card"><div className="stat-icon pending"><Clock3 size={22}/></div><div><span>Pendentes</span><strong>{pendentes}</strong></div></div>
        <div className="stat-card"><div className="stat-icon done"><CheckCircle2 size={22}/></div><div><span>Concluídas</span><strong>{feitas}</strong></div></div>
      </section>
      <section className="tasks-panel" aria-label="Lista de tarefas">
        <div className="tasks-head"><div><h2>{filtros.find(f => f.id === filtro).nome}</h2><span className="results-count">{visiveis.length} {visiveis.length === 1 ? "tarefa" : "tarefas"}</span></div><label className="search"><Search size={19}/><input aria-label="Buscar tarefas" placeholder="Buscar tarefas..." value={busca} onChange={e => setBusca(e.target.value)}/>{busca && <button aria-label="Limpar busca" onClick={() => setBusca("")} className="clear-search"><X size={16}/></button>}</label></div>
        <div className="tab-row" aria-label="Filtrar tarefas">{filtros.map(f => <button key={f.id} className={filtro === f.id ? "selected" : ""} onClick={() => escolherFiltro(f.id)} aria-pressed={filtro === f.id}>{f.id === "todas" ? "Todas" : f.nome}<span>{counts[f.id]}</span></button>)}</div>
        {erro && <div className="error banner" role="alert"><AlertCircle size={20}/><span>{erro}</span><button onClick={carregar}><RefreshCw size={16}/> Tentar novamente</button></div>}
        {loading ? <div className="empty-state" role="status"><Loader2 className="spin" size={32}/><h3>Carregando tarefas...</h3></div> : visiveis.length ? <ul className="task-list">{visiveis.map(t => <li key={t.id} className={"task-row" + (t.concluida ? " completed" : "")}>
          <button className="task-check" aria-label={t.concluida ? `Reabrir ${t.titulo}` : `Concluir ${t.titulo}`} onClick={() => alternar(t)} disabled={busyId !== null || !podeAlterar}>{busyId === t.id ? <Loader2 size={20} className="spin"/> : t.concluida ? <Check size={18} strokeWidth={3}/> : <Circle size={23}/>}</button>
          <div className="task-text"><h3>{t.titulo}</h3>{t.descricao && <p>{t.descricao}</p>}<span className="task-date"><CalendarDays size={13}/> {formatarData(t.criada_em)}</span></div>
          <span className={"status " + (t.concluida ? "done" : "pending")}><span/>{t.concluida ? "Concluída" : "Pendente"}</span>
          <div className="task-actions"><button className="icon-button" title="Editar tarefa" aria-label={`Editar ${t.titulo}`} disabled={busyId !== null || !podeAlterar} onClick={() => abrir(t)}><Pencil size={18}/></button><button className="icon-button trash" title="Excluir tarefa" aria-label={`Excluir ${t.titulo}`} disabled={busyId !== null || !podeAlterar} onClick={() => {setErroModal(""); setExclusao(t);}}><Trash2 size={18}/></button></div>
        </li>)}</ul> : !erro && <div className="empty-state"><div className="empty-icon"><ListTodo size={33}/></div><h3>{busca ? "Nenhum resultado" : filtro === "todas" ? "Tudo começa com uma tarefa" : "Sem tarefas nesta lista"}</h3><p>{busca ? "Tente buscar por outro título ou descrição." : filtro === "todas" ? "Adicione seus afazeres e acompanhe seu progresso aqui." : "As tarefas com esta situação aparecerão aqui."}</p>{!busca && filtro === "todas" && <button className="primary-button" disabled={!podeAlterar} onClick={() => abrir()}><Plus size={18}/> Criar primeira tarefa</button>}</div>}
      </section>
    </main>
    {help && <dialog ref={helpRef} className="modal jivas-modal" onCancel={e => {e.preventDefault(); setHelp(false);}}>
      <div className="modal-heading"><div className="help-identity"><span className="jivas-avatar large"/><div><h2>Jivas</h2><p>Guia da sua estação</p></div></div><button className="icon-button" onClick={() => setHelp(false)} aria-label="Fechar Jivas"><X size={22}/></button></div>
      <p>Estou aqui para ajudar a organizar suas missões. Escolha um passo:</p>
      <div className="help-steps"><button disabled={!podeAlterar} onClick={() => abrir()}><Plus size={20}/><span><strong>Criar uma missão</strong><small>Dê um nome à tarefa e adicione detalhes.</small></span><ArrowRight size={18}/></button><button onClick={() => escolherFiltro("pendentes")}><ListTodo size={20}/><span><strong>Focar nas pendências</strong><small>Veja o que falta e marque uma tarefa como concluída.</small></span><ArrowRight size={18}/></button><button onClick={() => escolherFiltro("concluidas")}><CheckCircle2 size={20}/><span><strong>Revisar seu progresso</strong><small>Confira suas conquistas ou reabra uma tarefa.</small></span><ArrowRight size={18}/></button></div>
      <div className="jivas-tip"><Rocket size={20}/><span>Dica: uma tarefa pequena e específica é mais fácil de iniciar. Você também pode editar ou excluir pelo menu de cada missão.</span></div>
    </dialog>}
    {modal && <TaskModal key={modal.tarefa?.id ?? "nova"} tarefa={modal.tarefa} fechar={fechar} salvar={salvar} saving={saving} erro={erroModal}/>}
    {exclusao && <ConfirmDelete tarefa={exclusao} fechar={fechar} excluir={excluir} saving={saving} erro={erroModal}/>}
    {aviso && <div className="toast" role="status"><CheckCircle2 size={20}/>{aviso}</div>}
  </div>;
}
