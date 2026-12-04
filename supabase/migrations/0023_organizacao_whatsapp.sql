-- Organização: WhatsApp de cada professor cadastrado pela direção.
alter table organization_members add column if not exists phone text;
