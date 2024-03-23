/*using Npgsql;
using System;

namespace spamoverflow_IbrahimCassim.Models
{
    public class Init
    {
        private NpgsqlDataSource? dataSource;
        public Init() { }
        public async Task<NpgsqlDataSource> initialiseDb()
        {
            var env = Environment.GetEnvironmentVariable("DB_CONN_BUILDER");
            if (env == null)
            {
                throw new ArgumentNullException("env", "var not set in compose");
            }

            //await using var dataSource = NpgsqlDataSource.Create(env);

            //Console.WriteLine($"success?{dataSource.ConnectionString}");
            Console.WriteLine($"testing {env}");

            try
            {
                await using var dataSource = NpgsqlDataSource.Create(env);
                Console.WriteLine($"succfdsfsdfsfsfess?{dataSource.ConnectionString}");
                return dataSource;
            }
            catch (Exception e)
            {
                Console.WriteLine($"{e}failed data connection");
                throw;
            }


        }
    }
}
*/