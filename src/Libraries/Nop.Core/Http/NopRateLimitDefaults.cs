namespace Nop.Core.Http;

/// <summary>
/// Represents default values related to HTTP rate limiting
/// </summary>
public static partial class NopRateLimitDefaults
{
    /// <summary>
    /// Gets the short-message prefix used for rate limit events in the system log
    /// </summary>
    public static string LogMessagePrefix => "Rate limit:";

    /// <summary>
    /// Gets the maximum number of retries after an outbound HTTP 429 response
    /// </summary>
    public static int MaxRetryAttempts => 3;

    /// <summary>
    /// Gets the base delay used for exponential backoff (doubled each attempt)
    /// </summary>
    public static TimeSpan BaseDelay => TimeSpan.FromSeconds(1);

    /// <summary>
    /// Gets the maximum delay applied for exponential backoff
    /// </summary>
    public static TimeSpan MaxDelay => TimeSpan.FromSeconds(30);

    /// <summary>
    /// Gets the default Retry-After value (seconds) added to inbound rate-limit responses
    /// </summary>
    public static int DefaultRetryAfterSeconds => 60;

    /// <summary>
    /// Gets the number of recent rate limit events shown on the admin log dashboard
    /// </summary>
    public static int AdminDashboardEventCount => 10;
}
