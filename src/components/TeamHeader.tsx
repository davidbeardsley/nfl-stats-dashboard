interface TeamHeaderProps {
  team: any;
}

export default function TeamHeader({ team }: TeamHeaderProps) {
  const logo = team.logos?.[0]?.href || team.logo;
  const record = team.record?.items?.[0]?.summary;

  return (
    <div className="card flex items-center gap-4">
      {logo && <img src={logo} alt={team.abbreviation} className="h-16 w-16" />}
      <div>
        <h1 className="text-2xl font-bold">{team.displayName}</h1>
        <p className="text-gray-500 dark:text-gray-400">
          {team.location} {team.name}
          {record && <span className="ml-2 font-medium">({record})</span>}
        </p>
      </div>
    </div>
  );
}
