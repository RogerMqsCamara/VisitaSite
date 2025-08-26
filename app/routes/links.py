from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, Response
from sqlalchemy import or_, desc
from datetime import datetime
import csv, io, json

from ..models import db, Link
from ..forms import LinkForm, STATUS_CHOICES

bp = Blueprint("links", __name__)

@bp.route("/")
def index():
    return redirect(url_for("links.list_links"))

@bp.route("/links", methods=["GET"])
def list_links():
    page = request.args.get("page", 1, type=int)
    q = request.args.get("q", "", type=str).strip()
    status = request.args.get("status", "", type=str).strip()
    d_ini = request.args.get("d_ini", "", type=str).strip()
    d_fim = request.args.get("d_fim", "", type=str).strip()
    order = request.args.get("order", "created_desc", type=str)

    query = Link.query

    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(Link.titulo.ilike(like), Link.site.ilike(like), Link.sobre.ilike(like))
        )

    if status in {"NAO_VISUALIZADO", "VISUALIZADO"}:
        query = query.filter(Link.status == status)

    def parse_date(s):
        try:
            return datetime.strptime(s, "%d/%m/%Y").date()
        except Exception:
            return None

    di = parse_date(d_ini) if d_ini else None
    df = parse_date(d_fim) if d_fim else None
    if di:
        query = query.filter(Link.data_visualizacao >= di)
    if df:
        query = query.filter(Link.data_visualizacao <= df)

    if order == "visualizacao_desc":
        query = query.order_by(desc(Link.data_visualizacao.nullslast()))
    elif order == "visualizacao_asc":
        query = query.order_by(Link.data_visualizacao.nullsfirst())
    else:
        query = query.order_by(desc(Link.created_at))

    pagination = query.paginate(page=page, per_page=12, error_out=False)
    return render_template(
        "links/list.html",
        pagination=pagination,
        items=pagination.items,
        q=q, status=status, d_ini=d_ini, d_fim=d_fim, order=order,
        STATUS_CHOICES=STATUS_CHOICES,
    )

@bp.route("/links/novo", methods=["GET", "POST"])
def create_link():
    form = LinkForm()
    if form.validate_on_submit():
        data_visualizacao = None
        if form.data_visualizacao.data:
            data_visualizacao = datetime.strptime(form.data_visualizacao.data, "%d/%m/%Y").date()
        link = Link(
            titulo=form.titulo.data.strip(),
            site=form.site.data.strip() if form.site.data else None,
            duracao=form.duracao.data.strip() if form.duracao.data else None,
            url=form.url.data.strip(),
            sobre=form.sobre.data.strip() if form.sobre.data else None,
            data_visualizacao=data_visualizacao,
            notas=form.notas.data,
            status=form.status.data,
        )
        db.session.add(link)
        db.session.commit()
        flash("Link criado com sucesso!", "success")
        return redirect(url_for("links.list_links"))
    return render_template("links/form.html", form=form, title="Novo Link")

@bp.route("/links/<int:link_id>/editar", methods=["GET", "POST"])
def edit_link(link_id):
    link = Link.query.get_or_404(link_id)
    form = LinkForm(obj=link)
    # Preenche o campo data_visualizacao no formato BR para exibição
    if request.method == "GET" and link.data_visualizacao:
        form.data_visualizacao.data = link.data_visualizacao.strftime("%d/%m/%Y")

    if form.validate_on_submit():
        link.titulo = form.titulo.data.strip()
        link.site = form.site.data.strip() if form.site.data else None
        link.duracao = form.duracao.data.strip() if form.duracao.data else None
        link.url = form.url.data.strip()
        link.sobre = form.sobre.data.strip() if form.sobre.data else None
        link.data_visualizacao = (
            datetime.strptime(form.data_visualizacao.data, "%d/%m/%Y").date()
            if form.data_visualizacao.data else None
        )
        link.notas = form.notas.data
        link.status = form.status.data
        db.session.commit()
        flash("Link atualizado com sucesso!", "success")
        return redirect(url_for("links.list_links"))
    return render_template("links/form.html", form=form, title="Editar Link")

@bp.route("/links/<int:link_id>/excluir", methods=["POST"])
def delete_link(link_id):
    link = Link.query.get_or_404(link_id)
    db.session.delete(link)
    db.session.commit()
    flash("Link excluído.", "info")
    return redirect(url_for("links.list_links"))

@bp.route("/links/<int:link_id>/toggle-status", methods=["POST"])
def toggle_status(link_id):
    link = Link.query.get_or_404(link_id)
    link.status = "VISUALIZADO" if link.status != "VISUALIZADO" else "NAO_VISUALIZADO"
    db.session.commit()
    return jsonify({"ok": True, "status": link.status})

@bp.route("/links/<int:link_id>/duplicar", methods=["POST"])
def duplicate(link_id):
    src = Link.query.get_or_404(link_id)
    clone = Link(
        titulo=src.titulo,
        site=src.site,
        duracao=src.duracao,
        url=src.url,
        sobre=src.sobre,
        data_visualizacao=src.data_visualizacao,
        notas=src.notas,
        status=src.status,
    )
    db.session.add(clone)
    db.session.commit()
    flash("Link duplicado.", "success")
    return redirect(url_for("links.list_links"))

@bp.route("/links/export.csv", methods=["GET"])
def export_csv():
    si = io.StringIO()
    writer = csv.writer(si)
    writer.writerow(["titulo","site","duracao","url","sobre","data_visualizacao","notas","status"])
    for l in Link.query.order_by(Link.created_at.desc()).all():
        writer.writerow([
            l.titulo or "", l.site or "", l.duracao or "", l.url or "",
            l.sobre or "", l.data_visualizacao.strftime("%d/%m/%Y") if l.data_visualizacao else "",
            l.notas or "", l.status or "",
        ])
    output = si.getvalue().encode("utf-8-sig")
    headers = {
        "Content-Disposition": "attachment; filename=links_export.csv",
        "Content-Type": "text/csv; charset=utf-8",
    }
    return Response(output, headers=headers)

@bp.route("/links/export.json", methods=["GET"])
def export_json():
    data = [l.to_dict() for l in Link.query.order_by(Link.created_at.desc()).all()]
    payload = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
    headers = {
        "Content-Disposition": "attachment; filename=links_export.json",
        "Content-Type": "application/json; charset=utf-8",
    }
    return Response(payload, headers=headers)

@bp.route("/links/importar", methods=["GET", "POST"])
def import_csv():
    if request.method == "GET":
        return render_template("links/import.html")

    f = request.files.get("arquivo")
    if not f:
        flash("Selecione um arquivo CSV.", "warning")
        return redirect(url_for("links.import_csv"))

    # Leitura
    content = f.stream.read().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content))
    added, skipped = 0, 0
    erros = []

    def parse_date_br(s: str):
        try:
            return datetime.strptime(s.strip(), "%d/%m/%Y").date()
        except Exception:
            return None

    for i, row in enumerate(reader, start=2):
        try:
            titulo = (row.get("titulo") or "").strip()
            url = (row.get("url") or "").strip()
            if not titulo or not url:
                skipped += 1
                erros.append(f"Linha {i}: título e url são obrigatórios.")
                continue

            l = Link(
                titulo=titulo,
                site=(row.get("site") or "").strip() or None,
                duracao=(row.get("duracao") or "").strip() or None,
                url=url,
                sobre=(row.get("sobre") or "").strip() or None,
                data_visualizacao=parse_date_br(row.get("data_visualizacao") or ""),
                notas=row.get("notas") or None,
                status=((row.get("status") or "").strip().upper() or "NAO_VISUALIZADO")
            )
            if l.status not in {"NAO_VISUALIZADO", "VISUALIZADO"}:
                l.status = "NAO_VISUALIZADO"
            db.session.add(l)
            added += 1
        except Exception as e:
            skipped += 1
            erros.append(f"Linha {i}: erro inesperado ({e}).")

    db.session.commit()
    if added:
        flash(f"Importação concluída: {added} adicionados, {skipped} ignorados.", "success")
    else:
        flash(f"Nenhuma linha válida importada. Ignorados: {skipped}.", "warning")
    if erros:
        flash("Ocorreram problemas em algumas linhas:\n- " + "\n- ".join(erros[:15]) + ("\n..." if len(erros) > 15 else ""), "danger")

    return redirect(url_for("links.list_links"))
