'use client';

interface RosterTableProps {
  athletes: any[];
  title: string;
}

export default function RosterTable({ athletes, title }: RosterTableProps) {
  return (
    <div className="card overflow-x-auto">
      <h3 className="mb-3 font-semibold">{title}</h3>
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-gray-200 dark:border-gray-700">
            <th className="pb-2 pr-4 text-left font-medium">#</th>
            <th className="pb-2 pr-4 text-left font-medium">Name</th>
            <th className="pb-2 px-2 text-center font-medium">POS</th>
            <th className="hidden pb-2 px-2 text-center font-medium sm:table-cell">Age</th>
            <th className="hidden pb-2 px-2 text-center font-medium md:table-cell">Exp</th>
            <th className="hidden pb-2 px-2 text-left font-medium lg:table-cell">College</th>
          </tr>
        </thead>
        <tbody>
          {athletes.map((player: any) => (
            <tr key={player.id} className="border-b border-gray-100 hover:bg-gray-50 dark:border-gray-800 dark:hover:bg-gray-800/50">
              <td className="py-1.5 pr-4 text-gray-400">{player.jersey || '-'}</td>
              <td className="py-1.5 pr-4 font-medium">{player.displayName}</td>
              <td className="px-2 py-1.5 text-center">{player.position?.abbreviation || '-'}</td>
              <td className="hidden px-2 py-1.5 text-center sm:table-cell">{player.age || '-'}</td>
              <td className="hidden px-2 py-1.5 text-center md:table-cell">{player.experience?.years ?? '-'}</td>
              <td className="hidden px-2 py-1.5 lg:table-cell">{player.college?.name || '-'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
