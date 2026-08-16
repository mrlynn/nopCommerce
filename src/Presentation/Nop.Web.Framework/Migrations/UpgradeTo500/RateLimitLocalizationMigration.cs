using FluentMigrator;
using Nop.Data;
using Nop.Data.Migrations;
using Nop.Web.Framework.Extensions;

namespace Nop.Web.Framework.Migrations.UpgradeTo500;

[NopUpdateMigration("2026-08-15 09:45:00", "5.00", UpdateMigrationType.Localization)]
public class RateLimitLocalizationMigration : MigrationBase
{
    /// <summary>Collect the UP migration expressions</summary>
    public override void Up()
    {
        if (!DataSettingsManager.IsDatabaseInstalled())
            return;

        this.AddOrUpdateLocaleResource(new Dictionary<string, string>
        {
            ["Admin.System.Log.RateLimitEvents"] = "Rate limit events",
            ["Admin.System.Log.RateLimitEvents.Filter"] = "Show in log grid",
            ["Admin.System.Log.RateLimitEvents.None"] = "No rate limit events have been logged yet.",
        });
    }

    /// <summary>Collects the DOWN migration expressions</summary>
    public override void Down()
    {
        //add the downgrade logic if necessary
    }
}
