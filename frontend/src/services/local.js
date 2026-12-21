const STORAGE_KEY = "feito.tarefas.v1";

function validar(dados) {
  const titulo = typeof dados?.titulo === "string" ? dados.titulo.trim() : "";
  if (!titulo || titulo.length > 120) throw new Error("Informe um título com até 120 caracteres.");
  const descricao = dados.descricao == null || dados.descricao === "" ? null : String(dados.descricao);
  if (descricao?.length > 1000) throw new Error("A descrição deve ter até 1000 caracteres.");
  return { titulo, descricao, concluida: Boolean(dados.concluida) };
}

export function createLocalService(storage = globalThis.localStorage, now = () => new Date()) {
  function ler() {
    try {
      const valor = JSON.parse(storage.getItem(STORAGE_KEY) || "[]");
      if (!Array.isArray(valor)) throw new Error();
      return valor;
    } catch {
      throw new Error("Não foi possível ler as tarefas salvas neste navegador.");
    }
  }
  function gravar(tarefas) {
    try { storage.setItem(STORAGE_KEY, JSON.stringify(tarefas)); }
    catch { throw new Error("Não foi possível salvar as tarefas neste navegador."); }
  }
  return {
    async listar() { return ler(); },
    async consultar(id) {
      const tarefa = ler().find(item => item.id === Number(id));
      if (!tarefa) throw new Error("Tarefa não encontrada.");
      return tarefa;
    },
    async criar(dados) {
      const tarefas = ler();
      const tarefa = { id: tarefas.reduce((max, item) => Math.max(max, item.id), 0) + 1, ...validar(dados), criada_em: now().toISOString() };
      gravar([...tarefas, tarefa]);
      return tarefa;
    },
    async atualizar(id, dados) {
      const tarefas = ler();
      const index = tarefas.findIndex(item => item.id === Number(id));
      if (index < 0) throw new Error("Tarefa não encontrada.");
      const tarefa = { ...tarefas[index], ...validar(dados) };
      tarefas[index] = tarefa;
      gravar(tarefas);
      return tarefa;
    },
    async excluir(id) {
      const tarefas = ler();
      if (!tarefas.some(item => item.id === Number(id))) throw new Error("Tarefa não encontrada.");
      gravar(tarefas.filter(item => item.id !== Number(id)));
      return null;
    },
  };
}

export { STORAGE_KEY };
